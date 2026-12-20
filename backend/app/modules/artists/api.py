from typing import Annotated

from fastapi import APIRouter, Query, UploadFile, status

from app.modules.artists.dependencies import ArtistServiceDep
from app.modules.artists.entity import ArtistCreate, ArtistRead, ArtistUpdate
from app.modules.users.auth.dependencies import AdminDep, CurrentUserDep

router = APIRouter(prefix="/artists", tags=["artists"])


@router.get("")
async def list_artists(
    artists: ArtistServiceDep,
    user: CurrentUserDep,
    q: Annotated[str | None, Query(max_length=200)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ArtistRead]:
    return [ArtistRead.model_validate(a) for a in await artists.list(q, limit, offset)]


@router.get("/{artist_id}")
async def get_artist(artist_id: int, artists: ArtistServiceDep, user: CurrentUserDep) -> ArtistRead:
    return ArtistRead.model_validate(await artists.get(artist_id))


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_artist(
    data: ArtistCreate, artists: ArtistServiceDep, admin: AdminDep
) -> ArtistRead:
    return ArtistRead.model_validate(await artists.create(data))


@router.patch("/{artist_id}")
async def update_artist(
    artist_id: int, data: ArtistUpdate, artists: ArtistServiceDep, admin: AdminDep
) -> ArtistRead:
    return ArtistRead.model_validate(await artists.update(artist_id, data))


@router.delete("/{artist_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_artist(artist_id: int, artists: ArtistServiceDep, admin: AdminDep) -> None:
    await artists.delete(artist_id)


@router.put("/{artist_id}/image")
async def set_artist_image(
    artist_id: int, file: UploadFile, artists: ArtistServiceDep, admin: AdminDep
) -> ArtistRead:
    return ArtistRead.model_validate(await artists.set_image(artist_id, file.file))


@router.delete("/{artist_id}/image")
async def remove_artist_image(
    artist_id: int, artists: ArtistServiceDep, admin: AdminDep
) -> ArtistRead:
    return ArtistRead.model_validate(await artists.remove_image(artist_id))
