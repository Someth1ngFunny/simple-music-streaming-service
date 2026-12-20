from unittest.mock import AsyncMock

import pytest

from app.infrastructure.db.models import Playlist, PlaylistTrack
from app.modules.playlists.entity import PlaylistCreate
from app.modules.playlists.exceptions import (
    PlaylistNotFoundError,
    TrackAlreadyInPlaylistError,
    TrackNotInPlaylistError,
)
from app.modules.playlists.repository import PlaylistRepository
from app.modules.playlists.service import PlaylistService
from app.modules.tracks.exceptions import TrackNotFoundError
from app.modules.tracks.service import TrackService


@pytest.fixture
def tracks() -> AsyncMock:
    return AsyncMock(spec=TrackService)


@pytest.fixture
def service(session, tracks) -> PlaylistService:
    service = PlaylistService(session, tracks)
    service.playlists = AsyncMock(spec=PlaylistRepository)
    service.playlists.get_by_id.return_value = Playlist(id=1, user_id=1, name="Mine")
    service.playlists.get_with_tracks.return_value = Playlist(id=1, user_id=1, name="Mine", tracks=[])
    service.playlists.next_position.return_value = 3
    return service


async def test_create_belongs_to_user(service, make_user):
    service.playlists.add.side_effect = lambda playlist: playlist

    playlist = await service.create(make_user(user_id=7), PlaylistCreate(name=" Road trip "))

    assert (playlist.user_id, playlist.name) == (7, "Road trip")


@pytest.mark.parametrize("action", ["get", "delete"])
async def test_foreign_playlist_looks_missing(service, make_user, action):
    stranger = make_user(user_id=2)

    with pytest.raises(PlaylistNotFoundError):
        await getattr(service, action)(stranger, 1)


async def test_add_track_appends_to_the_end(service, tracks, make_user):
    user = make_user()

    await service.add_track(user, 1, 42)

    tracks.get.assert_awaited_once_with(user, 42)
    entry = service.playlists.add_entry.await_args.args[0]
    assert (entry.playlist_id, entry.track_id, entry.position) == (1, 42, 3)


async def test_add_invisible_track_raises(service, tracks, make_user):
    tracks.get.side_effect = TrackNotFoundError

    with pytest.raises(TrackNotFoundError):
        await service.add_track(make_user(), 1, 42)
    service.playlists.add_entry.assert_not_awaited()


async def test_add_same_track_twice_raises_conflict(service, integrity_error, make_user):
    service.playlists.add_entry.side_effect = integrity_error("pk_playlist_tracks")

    with pytest.raises(TrackAlreadyInPlaylistError):
        await service.add_track(make_user(), 1, 42)


async def test_remove_track_not_in_playlist_raises(service, make_user):
    service.playlists.get_entry.return_value = None

    with pytest.raises(TrackNotInPlaylistError):
        await service.remove_track(make_user(), 1, 42)


async def test_remove_track(service, session, make_user):
    entry = PlaylistTrack(playlist_id=1, track_id=42, position=0)
    service.playlists.get_entry.return_value = entry

    await service.remove_track(make_user(), 1, 42)

    service.playlists.delete_entry.assert_awaited_once_with(entry)
    session.commit.assert_awaited_once()
