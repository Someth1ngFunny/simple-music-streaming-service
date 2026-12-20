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
)
from app.modules.files.repository import FileRepository
from app.modules.files.types import AudioInfo, StoredAudio

AUDIO_FORMATS: dict[type[FileType], tuple[str, str]] = {
    MP3: ("audio/mpeg", "mp3"),
    FLAC: ("audio/flac", "flac"),
    OggVorbis: ("audio/ogg", "ogg"),
    OggOpus: ("audio/ogg", "opus"),
    WAVE: ("audio/wav", "wav"),
}

DOWNLOAD_URL_TTL_SECONDS = 15 * 60


def _measure(fileobj: BinaryIO) -> int:
    size = fileobj.seek(0, os.SEEK_END)
    fileobj.seek(0)
    return size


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
        self.max_size_bytes = settings.upload_max_size_mb * 1024 * 1024

    async def get(self, file_id: int) -> File:
        file = await self.files.get_by_id(file_id)
        if file is None:
            raise FileRecordNotFoundError
        return file

    async def find_by_location(self, bucket: str, key: str) -> File | None:
        return await self.files.get_by_location(bucket, key)

    async def upload_audio(self, fileobj: BinaryIO) -> StoredAudio:
        size = _measure(fileobj)
        if size > self.max_size_bytes:
            raise FileTooLargeError(f"File is too large (max {settings.upload_max_size_mb} MB)")
        info = await asyncio.to_thread(_probe_audio, fileobj)

        key = f"audio/{uuid4()}.{info.extension}"
        await asyncio.to_thread(
            self.s3.upload_fileobj,
            fileobj,
            self.bucket,
            key,
            ExtraArgs={"ContentType": info.content_type},
        )
        try:
            file = await self.create(self.bucket, key, info.content_type, size)
        except Exception:
            await asyncio.to_thread(self.s3.delete_object, Bucket=self.bucket, Key=key)
            raise
        return StoredAudio(file=file, duration_ms=info.duration_ms)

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

    async def delete(self, file_id: int) -> None:
        file = await self.get(file_id)
        bucket, key = file.bucket, file.key
        await self.files.delete(file)
        await self.session.commit()
        await asyncio.to_thread(self.s3.delete_object, Bucket=bucket, Key=key)
