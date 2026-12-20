from collections.abc import AsyncGenerator, Collection, Sequence
from contextlib import asynccontextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.errors import violated_constraint
from app.infrastructure.db.models import Genre
from app.modules.genres.entity import GenreCreate, GenreUpdate
from app.modules.genres.exceptions import (
    GenreAlreadyExistsError,
    GenreInUseError,
    GenreNotFoundError,
)
from app.modules.genres.repository import GenreRepository


class GenreService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.genres = GenreRepository(session)

    async def get(self, genre_id: int) -> Genre:
        genre = await self.genres.get_by_id(genre_id)
        if genre is None:
            raise GenreNotFoundError
        return genre

    async def get_many(self, genre_ids: Collection[int]) -> Sequence[Genre]:
        unique_ids = set(genre_ids)
        genres = await self.genres.get_by_ids(unique_ids)
        if len(genres) != len(unique_ids):
            raise GenreNotFoundError
        return genres

    async def list(self, search: str | None, limit: int, offset: int) -> Sequence[Genre]:
        return await self.genres.list(search, limit, offset)

    async def create(self, data: GenreCreate) -> Genre:
        async with self._integrity_errors():
            genre = await self.genres.add(Genre(name=data.name))
            await self.session.commit()
        return genre

    async def update(self, genre_id: int, data: GenreUpdate) -> Genre:
        genre = await self.get(genre_id)
        if data.name is not None:
            genre.name = data.name
        async with self._integrity_errors():
            await self.session.commit()
        return genre

    async def delete(self, genre_id: int) -> None:
        genre = await self.get(genre_id)
        await self.genres.delete(genre)
        async with self._integrity_errors():
            await self.session.commit()

    @asynccontextmanager
    async def _integrity_errors(self) -> AsyncGenerator[None]:
        try:
            yield
        except IntegrityError as error:
            await self.session.rollback()
            constraint = violated_constraint(error)
            if constraint == "uq_genres_lower_name":
                raise GenreAlreadyExistsError from error
            if constraint == "fk_track_genres_genre_id_genres":
                raise GenreInUseError from error
            raise
