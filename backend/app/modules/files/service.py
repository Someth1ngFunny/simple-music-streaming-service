import asyncio
import os
from typing import BinaryIO
from uuid import uuid4

import mutagen
from botocore.client import BaseClient
from mutagen import FileType, MutagenError
from mutagen.flac import FLAC
from mutagen.mp3 import MP3
from mutagen.oggopus import OggOpus
from mutagen.oggvorbis import OggVorbis
from mutagen.wave import WAVE
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.infrastructure.db.errors import violated_constraint
from app.infrastructure.db.models import File
from app.modules.files.exceptions import (
    FileAlreadyExistsError,
    FileRecordNotFoundError,
    FileTooLargeError,
    NotAudioError,
    NotImageError,
)
from app.modules.files.repository import FileRepository
from app.modules.files.types import AudioInfo, HasImage, StoredAudio

AUDIO_FORMATS: dict[type[FileType], tuple[str, str]] = {
    MP3: ("audio/mpeg", "mp3"),
    FLAC: ("audio/flac", "flac"),
    OggVorbis: ("audio/ogg", "ogg"),
    OggOpus: ("audio/ogg", "opus"),
    WAVE: ("audio/wav", "wav"),
}

IMAGE_SIGNATURES: tuple[tuple[bytes, int, str, str], ...] = (
    (b"\xff\xd8\xff", 0, "image/jpeg", "jpg"),
    (b"\x89PNG\r\n\x1a\n", 0, "image/png", "png"),
    (b"WEBP", 8, "image/webp", "webp"),
)

DOWNLOAD_URL_TTL_SECONDS = 15 * 60

MEGABYTE = 1024 * 1024


def _measure(fileobj: BinaryIO) -> int:
    size = fileobj.seek(0, os.SEEK_END)
    fileobj.seek(0)
    return size


def _probe_image(fileobj: BinaryIO) -> tuple[str, str]:
    header = fileobj.read(16)
    fileobj.seek(0)
    for signature, offset, content_type, extension in IMAGE_SIGNATURES:
        if header[offset : offset + len(signature)] == signature:
            if extension == "webp" and not header.startswith(b"RIFF"):
                continue
            return content_type, extension
    raise NotImageError


def _probe_audio(fileobj: BinaryIO) -> AudioInfo:
    try:
        audio = mutagen.File(fileobj)
    except MutagenError as error:
        raise NotAudioError from error
    finally:
        fileobj.seek(0)

    audio_format = AUDIO_FORMATS.get(type(audio))
    if audio_format is None or not audio.info.length:
        raise NotAudioError
    content_type, extension = audio_format
    return AudioInfo(
        content_type=content_type,
        extension=extension,
        duration_ms=round(audio.info.length * 1000),
    )


class FileService:
    def __init__(self, session: AsyncSession, s3: BaseClient, s3_presign: BaseClient) -> None:
        self.session = session
        self.files = FileRepository(session)
        self.s3 = s3
        self.s3_presign = s3_presign
        self.bucket = settings.s3_bucket
        self.images_bucket = settings.s3_images_bucket
        self.audio_max_bytes = settings.audio_max_size_mb * MEGABYTE
        self.image_max_bytes = settings.image_max_size_mb * MEGABYTE

    async def get(self, file_id: int) -> File:
        file = await self.files.get_by_id(file_id)
        if file is None:
            raise FileRecordNotFoundError
        return file

    async def find_by_location(self, bucket: str, key: str) -> File | None:
        return await self.files.get_by_location(bucket, key)

    async def upload_audio(self, fileobj: BinaryIO) -> StoredAudio:
        size = _measure(fileobj)
        if size > self.audio_max_bytes:
            raise FileTooLargeError(f"File is too large (max {settings.audio_max_size_mb} MB)")
        info = await asyncio.to_thread(_probe_audio, fileobj)
        key = f"audio/{uuid4()}.{info.extension}"
        file = await self._store(fileobj, self.bucket, key, info.content_type, size)
        return StoredAudio(file=file, duration_ms=info.duration_ms)

    async def upload_image(self, fileobj: BinaryIO) -> File:
        size = _measure(fileobj)
        if size > self.image_max_bytes:
            raise FileTooLargeError(f"Image is too large (max {settings.image_max_size_mb} MB)")
        content_type, extension = _probe_image(fileobj)
        key = f"{uuid4()}.{extension}"
        return await self._store(fileobj, self.images_bucket, key, content_type, size)

    async def attach_image(self, owner: HasImage, fileobj: BinaryIO) -> None:
        image = await self.upload_image(fileobj)
        image_id, old_image_id = image.id, owner.image_file_id
        try:
            owner.image = image
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            await self.delete(image_id)
            raise
        if old_image_id is not None:
            await self.delete(old_image_id)

    async def detach_image(self, owner: HasImage) -> None:
        old_image_id = owner.image_file_id
        if old_image_id is None:
            return
        owner.image = None
        await self.session.commit()
        await self.delete(old_image_id)

    async def create(self, bucket: str, key: str, content_type: str, size_bytes: int) -> File:
        file = File(bucket=bucket, key=key, content_type=content_type, size_bytes=size_bytes)
        try:
            await self.files.add(file)
            await self.session.commit()
        except IntegrityError as error:
            await self.session.rollback()
            if violated_constraint(error) == "uq_files_bucket_key":
                raise FileAlreadyExistsError from error
            raise
        return file

    def download_url(self, file: File) -> str:
        return self.s3_presign.generate_presigned_url(
            "get_object",
            Params={"Bucket": file.bucket, "Key": file.key},
            ExpiresIn=DOWNLOAD_URL_TTL_SECONDS,
        )

    async def _store(
        self, fileobj: BinaryIO, bucket: str, key: str, content_type: str, size: int
    ) -> File:
        await asyncio.to_thread(
            self.s3.upload_fileobj, fileobj, bucket, key, ExtraArgs={"ContentType": content_type}
        )
        try:
            return await self.create(bucket, key, content_type, size)
        except Exception:
            await asyncio.to_thread(self.s3.delete_object, Bucket=bucket, Key=key)
            raise

    async def delete(self, file_id: int) -> None:
        file = await self.get(file_id)
        bucket, key = file.bucket, file.key
        await self.files.delete(file)
        await self.session.commit()
        await asyncio.to_thread(self.s3.delete_object, Bucket=bucket, Key=key)
