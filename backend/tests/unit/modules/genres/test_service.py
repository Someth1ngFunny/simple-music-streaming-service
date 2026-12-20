from unittest.mock import AsyncMock

import pytest

from app.infrastructure.db.models import Genre
from app.modules.genres.entity import GenreCreate, GenreUpdate
from app.modules.genres.exceptions import (
    GenreAlreadyExistsError,
    GenreInUseError,
    GenreNotFoundError,
)
from app.modules.genres.repository import GenreRepository
from app.modules.genres.service import GenreService


@pytest.fixture
def service(session) -> GenreService:
    service = GenreService(session)
    service.genres = AsyncMock(spec=GenreRepository)
    return service


async def test_get_many_with_missing_id_raises(service):
    service.genres.get_by_ids.return_value = [Genre(id=1, name="Rock")]

    with pytest.raises(GenreNotFoundError):
        await service.get_many([1, 2])


async def test_get_many_of_nothing_is_empty(service):
    service.genres.get_by_ids.return_value = []

    assert await service.get_many([]) == []


async def test_create_duplicate_name_raises_conflict(service, session, integrity_error):
    service.genres.add.side_effect = integrity_error("uq_genres_lower_name")

    with pytest.raises(GenreAlreadyExistsError):
        await service.create(GenreCreate(name="ROCK"))
    session.rollback.assert_awaited_once()


async def test_rename_to_taken_name_raises_conflict(service, session, integrity_error):
    service.genres.get_by_id.return_value = Genre(id=1, name="Jazz")
    session.commit.side_effect = integrity_error("uq_genres_lower_name")

    with pytest.raises(GenreAlreadyExistsError):
        await service.update(1, GenreUpdate(name="rock"))


async def test_delete_genre_in_use_raises_conflict(service, session, integrity_error):
    service.genres.get_by_id.return_value = Genre(id=1, name="Rock")
    session.commit.side_effect = integrity_error("fk_track_genres_genre_id_genres")

    with pytest.raises(GenreInUseError):
        await service.delete(1)


def test_name_keeps_case_and_is_stripped():
    assert GenreCreate(name="  EDM ").name == "EDM"
