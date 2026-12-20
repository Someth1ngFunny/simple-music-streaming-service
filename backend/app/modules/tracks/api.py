from typing import Annotated

from fastapi import APIRouter, Form, Query, UploadFile, status

from app.modules.tracks.dependencies import TrackServiceDep
from app.modules.tracks.entity import StreamUrl, TrackRead, TrackUpdate, TrackUploadForm
from app.modules.tracks.types import GenreMatch, TrackFilters
from app.modules.users.auth.dependencies import AdminDep, CurrentUserDep

router = APIRouter(prefix="/tracks", tags=["tracks"])


@router.get("")
async def list_tracks(
    tracks: TrackServiceDep,
    user: CurrentUserDep,
    artist_id: int | None = None,
    album_id: int | None = None,
    genre_id: Annotated[list[int], Query(max_length=20)] = [],
    genre_match: GenreMatch = GenreMatch.ANY,
    q: Annotated[str | None, Query(max_length=200)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[TrackRead]:
    filters = TrackFilters(
        artist_id=artist_id,
        album_id=album_id,
        genre_ids=frozenset(genre_id),
        genre_match=genre_match,
        search=q,
    )
    return [TrackRead.model_validate(t) for t in await tracks.list(user, filters, limit, offset)]


@router.get("/{track_id}")
async def get_track(track_id: int, tracks: TrackServiceDep, user: CurrentUserDep) -> TrackRead:
    return TrackRead.model_validate(await tracks.get(user, track_id))


@router.get("/{track_id}/stream")
async def get_stream_url(track_id: int, tracks: TrackServiceDep, user: CurrentUserDep) -> StreamUrl:
    return await tracks.stream_url(user, track_id)


@router.post("", status_code=status.HTTP_201_CREATED)
async def upload_track(
    form: Annotated[TrackUploadForm, Form()],
    file: UploadFile,
    tracks: TrackServiceDep,
    admin: AdminDep,
) -> TrackRead:
    return TrackRead.model_validate(await tracks.upload(admin, file.file, form.to_create()))


@router.patch("/{track_id}")
async def update_track(
    track_id: int, data: TrackUpdate, tracks: TrackServiceDep, admin: AdminDep
) -> TrackRead:
    return TrackRead.model_validate(await tracks.update(track_id, data))


@router.delete("/{track_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_track(track_id: int, tracks: TrackServiceDep, admin: AdminDep) -> None:
    await tracks.delete(track_id)


@router.put("/{track_id}/image")
async def set_track_image(
    track_id: int, file: UploadFile, tracks: TrackServiceDep, admin: AdminDep
) -> TrackRead:
    return TrackRead.model_validate(await tracks.set_image(track_id, file.file))


@router.delete("/{track_id}/image")
async def remove_track_image(track_id: int, tracks: TrackServiceDep, admin: AdminDep) -> TrackRead:
    return TrackRead.model_validate(await tracks.remove_image(track_id))
