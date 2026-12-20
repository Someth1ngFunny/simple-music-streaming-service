from typing import Annotated

from fastapi import APIRouter, Query, status

from app.modules.genres.dependencies import GenreServiceDep
from app.modules.genres.entity import GenreCreate, GenreRead, GenreUpdate
from app.modules.users.auth.dependencies import AdminDep, CurrentUserDep

router = APIRouter(prefix="/genres", tags=["genres"])


@router.get("")
async def list_genres(
    genres: GenreServiceDep,
    user: CurrentUserDep,
    q: Annotated[str | None, Query(max_length=50)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[GenreRead]:
    return [GenreRead.model_validate(g) for g in await genres.list(q, limit, offset)]


@router.get("/{genre_id}")
async def get_genre(genre_id: int, genres: GenreServiceDep, user: CurrentUserDep) -> GenreRead:
    return GenreRead.model_validate(await genres.get(genre_id))


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_genre(data: GenreCreate, genres: GenreServiceDep, admin: AdminDep) -> GenreRead:
    return GenreRead.model_validate(await genres.create(data))


@router.patch("/{genre_id}")
async def update_genre(
    genre_id: int, data: GenreUpdate, genres: GenreServiceDep, admin: AdminDep
) -> GenreRead:
    return GenreRead.model_validate(await genres.update(genre_id, data))


@router.delete("/{genre_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_genre(genre_id: int, genres: GenreServiceDep, admin: AdminDep) -> None:
    await genres.delete(genre_id)
