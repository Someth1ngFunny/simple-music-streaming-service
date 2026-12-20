import io
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.infrastructure.db.models import File
from app.modules.files.exceptions import (
    FileAlreadyExistsError,
    FileRecordNotFoundError,
    FileTooLargeError,
    NotAudioError,
    NotImageError,
)
from app.modules.files.repository import FileRepository
from app.modules.files.service import FileService, _probe_audio, _probe_image


@pytest.fixture
def s3() -> MagicMock:
    return MagicMock()


@pytest.fixture
def service(session, s3) -> FileService:
    service = FileService(session, s3, s3)
    service.files = AsyncMock(spec=FileRepository)
    service.files.add.side_effect = lambda file: file
    return service


def test_probe_detects_wav_and_duration(wav_bytes):
    info = _probe_audio(io.BytesIO(wav_bytes(2.5)))

    assert (info.content_type, info.extension, info.duration_ms) == ("audio/wav", "wav", 2500)


@pytest.mark.parametrize("content", [b"", b"definitely not audio" * 100])
def test_probe_rejects_non_audio(content):
    with pytest.raises(NotAudioError):
        _probe_audio(io.BytesIO(content))


def test_probe_rewinds_the_file(wav_bytes):
    audio = io.BytesIO(wav_bytes(1))

    _probe_audio(audio)

    assert audio.tell() == 0


async def test_upload_stores_object_and_row(service, s3, session, wav_bytes):
    content = wav_bytes(1)

    stored = await service.upload_audio(io.BytesIO(content))

    _, bucket, key = s3.upload_fileobj.call_args.args
    assert key.startswith("audio/") and key.endswith(".wav")
    assert s3.upload_fileobj.call_args.kwargs["ExtraArgs"] == {"ContentType": "audio/wav"}
    assert (stored.file.key, stored.file.size_bytes, stored.duration_ms) == (key, len(content), 1000)
    session.commit.assert_awaited_once()


async def test_upload_too_large_never_reaches_s3(service, s3, wav_bytes):
    service.audio_max_bytes = 10

    with pytest.raises(FileTooLargeError):
        await service.upload_audio(io.BytesIO(wav_bytes(1)))
    s3.upload_fileobj.assert_not_called()


async def test_upload_non_audio_never_reaches_s3(service, s3):
    with pytest.raises(NotAudioError):
        await service.upload_audio(io.BytesIO(b"not audio" * 100))
    s3.upload_fileobj.assert_not_called()


async def test_upload_removes_object_when_db_write_fails(service, s3, session, wav_bytes):
    session.commit.side_effect = RuntimeError("DB is down")

    with pytest.raises(RuntimeError):
        await service.upload_audio(io.BytesIO(wav_bytes(1)))

    uploaded_key = s3.upload_fileobj.call_args.args[2]
    s3.delete_object.assert_called_once_with(Bucket="tracks", Key=uploaded_key)


async def test_create_duplicate_location_raises_conflict(service, integrity_error):
    service.files.add.side_effect = integrity_error("uq_files_bucket_key")

    with pytest.raises(FileAlreadyExistsError):
        await service.create("tracks", "audio/a.wav", "audio/wav", 1)


async def test_delete_removes_row_then_object(service, s3, session):
    service.files.get_by_id.return_value = File(id=1, bucket="tracks", key="audio/a.wav")
    calls = MagicMock()
    session.commit.side_effect = lambda: calls.commit()
    s3.delete_object.side_effect = lambda **kwargs: calls.delete_object(**kwargs)

    await service.delete(1)

    assert [c[0] for c in calls.mock_calls] == ["commit", "delete_object"]
    s3.delete_object.assert_called_once_with(Bucket="tracks", Key="audio/a.wav")


async def test_delete_missing_file_raises(service):
    service.files.get_by_id.return_value = None

    with pytest.raises(FileRecordNotFoundError):
        await service.delete(1)


def test_download_url_is_presigned_get(service, s3):
    s3.generate_presigned_url.return_value = "https://signed"

    url = service.download_url(File(bucket="tracks", key="audio/a.wav"))

    assert url == "https://signed"
    s3.generate_presigned_url.assert_called_once_with(
        "get_object", Params={"Bucket": "tracks", "Key": "audio/a.wav"}, ExpiresIn=900
    )


PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 32
WEBP = b"RIFF\x00\x00\x00\x00WEBPVP8 " + b"\x00" * 32


@pytest.mark.parametrize(
    ("content", "expected"),
    [(PNG, ("image/png", "png")), (JPEG, ("image/jpeg", "jpg")), (WEBP, ("image/webp", "webp"))],
)
def test_probe_detects_image_by_content(content, expected):
    assert _probe_image(io.BytesIO(content)) == expected


@pytest.mark.parametrize("content", [b"", b"GIF89a" + b"\x00" * 32, b"RIFF\x00\x00\x00\x00WAVEfmt "])
def test_probe_rejects_unsupported_images(content):
    with pytest.raises(NotImageError):
        _probe_image(io.BytesIO(content))


async def test_upload_image_goes_to_images_bucket(service, s3):
    image = await service.upload_image(io.BytesIO(PNG))

    _, bucket, key = s3.upload_fileobj.call_args.args
    assert (bucket, image.bucket) == ("images", "images")
    assert key.endswith(".png") and "/" not in key
    assert image.content_type == "image/png"


async def test_upload_image_too_large_never_reaches_s3(service, s3):
    service.image_max_bytes = 10

    with pytest.raises(FileTooLargeError):
        await service.upload_image(io.BytesIO(PNG))
    s3.upload_fileobj.assert_not_called()


class Owner:
    def __init__(self, image_file_id=None):
        self.image_file_id = image_file_id
        self.image = None


async def test_attach_image_replaces_and_deletes_old_file(service, session):
    owner = Owner(image_file_id=5)
    new_image = File(id=9, bucket="images", key="new.png")
    service.upload_image = AsyncMock(return_value=new_image)
    service.delete = AsyncMock()

    await service.attach_image(owner, io.BytesIO(PNG))

    assert owner.image is new_image
    session.commit.assert_awaited_once()
    service.delete.assert_awaited_once_with(5)


async def test_attach_image_failure_deletes_new_file_and_keeps_old(service, session):
    owner = Owner(image_file_id=5)
    service.upload_image = AsyncMock(return_value=File(id=9, bucket="images", key="new.png"))
    service.delete = AsyncMock()
    session.commit.side_effect = RuntimeError("DB is down")

    with pytest.raises(RuntimeError):
        await service.attach_image(owner, io.BytesIO(PNG))
    session.rollback.assert_awaited_once()
    service.delete.assert_awaited_once_with(9)


async def test_detach_image_clears_link_then_deletes_file(service, session):
    owner = Owner(image_file_id=5)
    service.delete = AsyncMock()

    await service.detach_image(owner)

    assert owner.image is None
    session.commit.assert_awaited_once()
    service.delete.assert_awaited_once_with(5)


async def test_detach_without_image_does_nothing(service, session):
    service.delete = AsyncMock()

    await service.detach_image(Owner())

    session.commit.assert_not_awaited()
    service.delete.assert_not_awaited()
