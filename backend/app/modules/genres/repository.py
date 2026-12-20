from collections.abc import Collection, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.models import Genre


class GenreRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, genre_id: int) -> Genre | None:
        return await self.session.get(Genre, genre_id)

    async def get_by_ids(self, genre_ids: Collection[int]) -> Sequence[Genre]:
        return (await self.session.scalars(select(Genre).where(Genre.id.in_(genre_ids)))).all()

    async def list(self, search: str | None, limit: int, offset: int) -> Sequence[Genre]:
        query = select(Genre).order_by(Genre.name, Genre.id).limit(limit).offset(offset)
        if search:
            query = query.where(Genre.name.icontains(search, autoescape=True))
        return (await self.session.scalars(query)).all()

    async def add(self, genre: Genre) -> Genre:
        self.session.add(genre)
        await self.session.flush()
        return genre

    async def delete(self, genre: Genre) -> None:
        await self.session.delete(genre)
