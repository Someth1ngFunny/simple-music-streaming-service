import io
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.infrastructure.db.models import (
    Artist,
    ArtistRole,
    File,
    Track,
    TrackArtist,
    TrackFile,
    TrackFileKind,
    TrackStatus,
    UserRole,
)
from app.modules.albums.exceptions import AlbumNotFoundError
from app.modules.albums.service import AlbumService
from app.modules.artists.service import ArtistService
from app.modules.files.service import FileService
from app.modules.files.types import StoredAudio
from app.modules.genres.service import GenreService
from app.modules.tracks.entity import TrackArtistIn, TrackCreate
from app.modules.tracks.exceptions import TrackAudioMissingError, TrackNotFoundError
from app.modules.tracks.repository import TrackRepository
from app.modules.tracks.service import TrackService

ARTIST = Artist(id=1, name="Artist")


@pytest.fixture
def files() -> AsyncMock:
    files = AsyncMock(spec=FileService)
    files.upload_audio.return_value = StoredAudio(file=File(id=10, key="audio/a.wav"), duration_ms=3000)
    files.download_url = MagicMock(return_value="https://signed")
    return files


@pytest.fixture
def service(session, files) -> TrackService:
    service = TrackService(session, files)
    service.tracks = AsyncMock(spec=TrackRepository)
    service.tracks.add.side_effect = lambda track: track
    service.artists = AsyncMock(spec=ArtistService)
    service.artists.get_many.return_value = [ARTIST]
    service.albums = AsyncMock(spec=AlbumService)
    service.genres = AsyncMock(spec=GenreService)
    service.genres.get_many.return_value = []
    return service


def create_data(**overrides) -> TrackCreate:
    return TrackCreate(**{"name": "Song", "artists": [{"artist_id": 1}], **overrides})


async def test_users_see_only_ready_tracks(service, make_user):
    service.tracks.get_by_id.return_value = None

    with pytest.raises(TrackNotFoundError):
        await service.get(make_user(), 1)
    assert service.tracks.get_by_id.await_args.args[1] == (TrackStatus.READY,)


async def test_admins_see_tracks_in_any_status(service, make_user):
    await service.get(make_user(role=UserRole.ADMIN), 1)

    assert service.tracks.get_by_id.await_args.args[1] is None


async def test_upload_checks_metadata_before_uploading_file(service, files, make_user):
    service.albums.get.side_effect = AlbumNotFoundError

    with pytest.raises(AlbumNotFoundError):
        await service.upload(make_user(role=UserRole.ADMIN), io.BytesIO(), create_data(album_id=5))
    files.upload_audio.assert_not_awaited()


async def test_upload_builds_track_from_file_and_metadata(service, session, make_user):
    admin = make_user(role=UserRole.ADMIN)

    await service.upload(admin, io.BytesIO(), create_data())

    track = service.tracks.add.await_args.args[0]
    assert (track.duration_ms, track.status, track.uploaded_by) == (3000, TrackStatus.READY, admin.id)
    assert [(link.artist, link.role, link.position) for link in track.artists] == [
        (ARTIST, ArtistRole.MAIN, 0)
    ]
    assert track.files[0].kind == TrackFileKind.ORIGINAL
    session.commit.assert_awaited_once()


async def test_upload_deletes_file_when_track_insert_fails(service, files, session, make_user):
    service.tracks.add.side_effect = RuntimeError("DB is down")

    with pytest.raises(RuntimeError):
        await service.upload(make_user(role=UserRole.ADMIN), io.BytesIO(), create_data())
    session.rollback.assert_awaited_once()
    files.delete.assert_awaited_once_with(10)


def test_set_artists_reuses_existing_links():
    kept = TrackArtist(artist_id=1, role=ArtistRole.MAIN, position=0)
    removed = TrackArtist(artist_id=2, role=ArtistRole.FEATURED, position=1)
    track = Track(artists=[kept, removed])
    artists = {1: Artist(id=1, name="A"), 3: Artist(id=3, name="C")}

    TrackService._set_artists(
        track,
        [TrackArtistIn(artist_id=3), TrackArtistIn(artist_id=1, role=ArtistRole.FEATURED)],
        artists,
    )

    added, reused = track.artists
    assert reused is kept and (reused.role, reused.position) == (ArtistRole.FEATURED, 1)
    assert added.artist is artists[3] and added.position == 0
    assert removed not in track.artists


async def test_delete_removes_track_then_its_files(service, files, session):
    service.tracks.get_by_id.return_value = Track(
        id=1, files=[TrackFile(kind=TrackFileKind.ORIGINAL, file_id=10)]
    )

    await service.delete(1)

    service.tracks.delete.assert_awaited_once()
    session.commit.assert_awaited_once()
    files.delete.assert_awaited_once_with(10)


async def test_stream_url_signs_original_file(service, make_user):
    original = File(id=10, key="audio/a.wav", content_type="audio/wav")
    service.tracks.get_by_id.return_value = Track(
        id=1, files=[TrackFile(kind=TrackFileKind.ORIGINAL, file=original)]
    )

    stream = await service.stream_url(make_user(), 1)

    assert (stream.url, stream.content_type, stream.expires_in_seconds) == (
        "https://signed",
        "audio/wav",
        900,
    )


async def test_stream_url_without_audio_raises(service, make_user):
    service.tracks.get_by_id.return_value = Track(id=1, files=[])

    with pytest.raises(TrackAudioMissingError):
        await service.stream_url(make_user(), 1)


async def test_delete_also_deletes_track_image(service, files):
    service.tracks.get_by_id.return_value = Track(
        id=1, image_file_id=20, files=[TrackFile(kind=TrackFileKind.ORIGINAL, file_id=10)]
    )

    await service.delete(1)

    assert [c.args[0] for c in files.delete.await_args_list] == [10, 20]
