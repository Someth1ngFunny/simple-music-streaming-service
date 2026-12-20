from typing import Annotated

from fastapi import APIRouter, Query, UploadFile, status

from app.modules.albums.dependencies import AlbumServiceDep
from app.modules.albums.entity import AlbumCreate, AlbumRead, AlbumUpdate
from app.modules.users.auth.dependencies import AdminDep, CurrentUserDep

router = APIRouter(prefix="/albums", tags=["albums"])


@router.get("")
async def list_albums(
    albums: AlbumServiceDep,
    user: CurrentUserDep,
    artist_id: int | None = None,
    q: Annotated[str | None, Query(max_length=200)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[AlbumRead]:
    return [AlbumRead.model_validate(a) for a in await albums.list(artist_id, q, limit, offset)]


@router.get("/{album_id}")
async def get_album(album_id: int, albums: AlbumServiceDep, user: CurrentUserDep) -> AlbumRead:
    return AlbumRead.model_validate(await albums.get(album_id))


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_album(data: AlbumCreate, albums: AlbumServiceDep, admin: AdminDep) -> AlbumRead:
    return AlbumRead.model_validate(await albums.create(data))


@router.patch("/{album_id}")
async def update_album(
    album_id: int, data: AlbumUpdate, albums: AlbumServiceDep, admin: AdminDep
) -> AlbumRead:
    return AlbumRead.model_validate(await albums.update(album_id, data))


@router.delete("/{album_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_album(album_id: int, albums: AlbumServiceDep, admin: AdminDep) -> None:
    await albums.delete(album_id)


@router.put("/{album_id}/image")
async def set_album_image(
    album_id: int, file: UploadFile, albums: AlbumServiceDep, admin: AdminDep
) -> AlbumRead:
    return AlbumRead.model_validate(await albums.set_image(album_id, file.file))


@router.delete("/{album_id}/image")
async def remove_album_image(
    album_id: int, albums: AlbumServiceDep, admin: AdminDep
) -> AlbumRead:
    return AlbumRead.model_validate(await albums.remove_image(album_id))
