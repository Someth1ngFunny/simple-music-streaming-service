from collections.abc import Collection, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.infrastructure.db.models import Artist


class ArtistRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, artist_id: int) -> Artist | None:
        return await self.session.get(
            Artist, artist_id, options=[selectinload(Artist.image)], populate_existing=True
        )

    async def get_by_ids(self, artist_ids: Collection[int]) -> Sequence[Artist]:
        query = select(Artist).where(Artist.id.in_(artist_ids)).options(selectinload(Artist.image))
        return (await self.session.scalars(query)).all()

    async def list(self, search: str | None, limit: int, offset: int) -> Sequence[Artist]:
        query = (
            select(Artist)
            .options(selectinload(Artist.image))
            .order_by(Artist.name, Artist.id)
            .limit(limit)
            .offset(offset)
        )
        if search:
            query = query.where(Artist.name.icontains(search, autoescape=True))
        return (await self.session.scalars(query)).all()

    async def add(self, artist: Artist) -> Artist:
        self.session.add(artist)
        await self.session.flush()
        return artist

    async def delete(self, artist: Artist) -> None:
        await self.session.delete(artist)
