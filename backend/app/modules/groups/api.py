from typing import Annotated

from fastapi import APIRouter, Query, status

from app.modules.groups.dependencies import GroupServiceDep
from app.modules.groups.entity import (
    GroupCreate,
    GroupDetail,
    GroupRead,
    GroupTrackAdd,
    GroupUpdate,
)
from app.modules.users.auth.dependencies import CurrentUserDep

router = APIRouter(prefix="/groups", tags=["groups"])


@router.get("")
async def list_groups(
    groups: GroupServiceDep,
    user: CurrentUserDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[GroupRead]:
    return [GroupRead.model_validate(g) for g in await groups.list(user, limit, offset)]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_group(data: GroupCreate, groups: GroupServiceDep, user: CurrentUserDep) -> GroupDetail:
    return GroupDetail.model_validate(await groups.create(user, data))


@router.get("/{group_id}")
async def get_group(group_id: int, groups: GroupServiceDep, user: CurrentUserDep) -> GroupDetail:
    return GroupDetail.model_validate(await groups.get(user, group_id))


@router.patch("/{group_id}")
async def update_group(
    group_id: int, data: GroupUpdate, groups: GroupServiceDep, user: CurrentUserDep
) -> GroupDetail:
    return GroupDetail.model_validate(await groups.update(user, group_id, data))


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_group(group_id: int, groups: GroupServiceDep, user: CurrentUserDep) -> None:
    await groups.delete(user, group_id)


@router.post("/{group_id}/tracks", status_code=status.HTTP_201_CREATED)
async def add_track(
    group_id: int, data: GroupTrackAdd, groups: GroupServiceDep, user: CurrentUserDep
) -> GroupDetail:
    return GroupDetail.model_validate(await groups.add_track(user, group_id, data.track_id))


@router.delete("/{group_id}/tracks/{track_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_track(
    group_id: int, track_id: int, groups: GroupServiceDep, user: CurrentUserDep
) -> None:
    await groups.remove_track(user, group_id, track_id)
