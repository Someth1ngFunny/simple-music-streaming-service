from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.infrastructure.db.models import Album, Artist

LOAD_RELATIONS = (
    selectinload(Album.artist).selectinload(Artist.image),
    selectinload(Album.image),
)


class AlbumRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, album_id: int) -> Album | None:
        return await self.session.get(
            Album, album_id, options=LOAD_RELATIONS, populate_existing=True
        )

    async def list(
        self, artist_id: int | None, search: str | None, limit: int, offset: int
    ) -> Sequence[Album]:
        query = (
            select(Album)
            .options(*LOAD_RELATIONS)
            .order_by(Album.name, Album.id)
            .limit(limit)
            .offset(offset)
        )
        if artist_id is not None:
            query = query.where(Album.artist_id == artist_id)
        if search:
            query = query.where(Album.name.icontains(search, autoescape=True))
        return (await self.session.scalars(query)).all()

    async def add(self, album: Album) -> Album:
        self.session.add(album)
        await self.session.flush()
        return album

    async def delete(self, album: Album) -> None:
        await self.session.delete(album)
