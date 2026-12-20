from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.infrastructure.db.models import Playlist, PlaylistTrack
from app.modules.tracks.repository import LOAD_RELATIONS as TRACK_RELATIONS


class PlaylistRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, playlist_id: int) -> Playlist | None:
        return await self.session.get(Playlist, playlist_id)

    async def get_with_tracks(self, playlist_id: int) -> Playlist | None:
        return await self.session.scalar(
            select(Playlist)
            .where(Playlist.id == playlist_id)
            .options(
                selectinload(Playlist.tracks)
                .selectinload(PlaylistTrack.track)
                .options(*TRACK_RELATIONS)
            )
            .execution_options(populate_existing=True)
        )

    async def list_for_user(self, user_id: int, limit: int, offset: int) -> Sequence[Playlist]:
        query = (
            select(Playlist)
            .where(Playlist.user_id == user_id)
            .order_by(Playlist.created_at.desc(), Playlist.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return (await self.session.scalars(query)).all()

    async def add(self, playlist: Playlist) -> Playlist:
        self.session.add(playlist)
        await self.session.flush()
        return playlist

    async def delete(self, playlist: Playlist) -> None:
        await self.session.delete(playlist)

    async def get_entry(self, playlist_id: int, track_id: int) -> PlaylistTrack | None:
        return await self.session.get(PlaylistTrack, (playlist_id, track_id))

    async def next_position(self, playlist_id: int) -> int:
        return await self.session.scalar(
            select(func.coalesce(func.max(PlaylistTrack.position), -1) + 1).where(
                PlaylistTrack.playlist_id == playlist_id
            )
        )

    async def add_entry(self, entry: PlaylistTrack) -> PlaylistTrack:
        self.session.add(entry)
        await self.session.flush()
        return entry

    async def delete_entry(self, entry: PlaylistTrack) -> None:
        await self.session.delete(entry)
