from collections.abc import Sequence

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.errors import violated_constraint
from app.infrastructure.db.models import Playlist, PlaylistTrack, User
from app.modules.playlists.entity import PlaylistCreate, PlaylistUpdate
from app.modules.playlists.exceptions import (
    PlaylistNotFoundError,
    TrackAlreadyInPlaylistError,
    TrackNotInPlaylistError,
)
from app.modules.playlists.repository import PlaylistRepository
from app.modules.tracks.exceptions import TrackNotFoundError
from app.modules.tracks.service import TrackService


class PlaylistService:
    def __init__(self, session: AsyncSession, tracks: TrackService) -> None:
        self.session = session
        self.playlists = PlaylistRepository(session)
        self.tracks = tracks

    async def list(self, user: User, limit: int, offset: int) -> Sequence[Playlist]:
        return await self.playlists.list_for_user(user.id, limit, offset)

    async def get(self, user: User, playlist_id: int) -> Playlist:
        return await self._get_owned(user, playlist_id, with_tracks=True)

    async def create(self, user: User, data: PlaylistCreate) -> Playlist:
        playlist = await self.playlists.add(Playlist(user_id=user.id, name=data.name, tracks=[]))
        await self.session.commit()
        return playlist

    async def update(self, user: User, playlist_id: int, data: PlaylistUpdate) -> Playlist:
        playlist = await self._get_owned(user, playlist_id, with_tracks=True)
        if data.name is not None:
            playlist.name = data.name
        await self.session.commit()
        return playlist

    async def delete(self, user: User, playlist_id: int) -> None:
        playlist = await self._get_owned(user, playlist_id)
        await self.playlists.delete(playlist)
        await self.session.commit()

    async def add_track(self, user: User, playlist_id: int, track_id: int) -> Playlist:
        await self._get_owned(user, playlist_id)
        await self.tracks.get(user, track_id)
        position = await self.playlists.next_position(playlist_id)
        try:
            await self.playlists.add_entry(
                PlaylistTrack(playlist_id=playlist_id, track_id=track_id, position=position)
            )
            await self.session.commit()
        except IntegrityError as error:
            await self.session.rollback()
            constraint = violated_constraint(error)
            if constraint == "pk_playlist_tracks":
                raise TrackAlreadyInPlaylistError from error
            if constraint == "fk_playlist_tracks_track_id_tracks":
                raise TrackNotFoundError from error
            raise
        return await self._get_owned(user, playlist_id, with_tracks=True)

    async def remove_track(self, user: User, playlist_id: int, track_id: int) -> None:
        await self._get_owned(user, playlist_id)
        entry = await self.playlists.get_entry(playlist_id, track_id)
        if entry is None:
            raise TrackNotInPlaylistError
        await self.playlists.delete_entry(entry)
        await self.session.commit()

    async def _get_owned(self, user: User, playlist_id: int, with_tracks: bool = False) -> Playlist:
        if with_tracks:
            playlist = await self.playlists.get_with_tracks(playlist_id)
        else:
            playlist = await self.playlists.get_by_id(playlist_id)
        if playlist is None or playlist.user_id != user.id:
            raise PlaylistNotFoundError
        return playlist
