from typing import Annotated

from fastapi import APIRouter, Query, status

from app.modules.playlists.dependencies import PlaylistServiceDep
from app.modules.playlists.entity import (
    PlaylistCreate,
    PlaylistDetail,
    PlaylistRead,
    PlaylistTrackAdd,
    PlaylistUpdate,
)
from app.modules.users.auth.dependencies import CurrentUserDep

router = APIRouter(prefix="/playlists", tags=["playlists"])


@router.get("")
async def list_playlists(
    playlists: PlaylistServiceDep,
    user: CurrentUserDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[PlaylistRead]:
    return [PlaylistRead.model_validate(g) for g in await playlists.list(user, limit, offset)]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_playlist(data: PlaylistCreate, playlists: PlaylistServiceDep, user: CurrentUserDep) -> PlaylistDetail:
    return PlaylistDetail.model_validate(await playlists.create(user, data))


@router.get("/{playlist_id}")
async def get_playlist(playlist_id: int, playlists: PlaylistServiceDep, user: CurrentUserDep) -> PlaylistDetail:
    return PlaylistDetail.model_validate(await playlists.get(user, playlist_id))


@router.patch("/{playlist_id}")
async def update_playlist(
    playlist_id: int, data: PlaylistUpdate, playlists: PlaylistServiceDep, user: CurrentUserDep
) -> PlaylistDetail:
    return PlaylistDetail.model_validate(await playlists.update(user, playlist_id, data))


@router.delete("/{playlist_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_playlist(playlist_id: int, playlists: PlaylistServiceDep, user: CurrentUserDep) -> None:
    await playlists.delete(user, playlist_id)


@router.post("/{playlist_id}/tracks", status_code=status.HTTP_201_CREATED)
async def add_track(
    playlist_id: int, data: PlaylistTrackAdd, playlists: PlaylistServiceDep, user: CurrentUserDep
) -> PlaylistDetail:
    return PlaylistDetail.model_validate(await playlists.add_track(user, playlist_id, data.track_id))


@router.delete("/{playlist_id}/tracks/{track_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_track(
    playlist_id: int, track_id: int, playlists: PlaylistServiceDep, user: CurrentUserDep
) -> None:
    await playlists.remove_track(user, playlist_id, track_id)
