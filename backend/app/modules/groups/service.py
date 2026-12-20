from collections.abc import Sequence

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.errors import violated_constraint
from app.infrastructure.db.models import Group, GroupTrack, User
from app.modules.groups.entity import GroupCreate, GroupUpdate
from app.modules.groups.exceptions import (
    GroupNotFoundError,
    TrackAlreadyInGroupError,
    TrackNotFoundError,
    TrackNotInGroupError,
)
from app.modules.groups.repository import GroupRepository


class GroupService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.groups = GroupRepository(session)

    async def list(self, user: User, limit: int, offset: int) -> Sequence[Group]:
        return await self.groups.list_for_user(user.id, limit, offset)

    async def get(self, user: User, group_id: int) -> Group:
        return await self._get_owned(user, group_id, with_tracks=True)

    async def create(self, user: User, data: GroupCreate) -> Group:
        group = await self.groups.add(Group(user_id=user.id, name=data.name, tracks=[]))
        await self.session.commit()
        return group

    async def update(self, user: User, group_id: int, data: GroupUpdate) -> Group:
        group = await self._get_owned(user, group_id, with_tracks=True)
        if data.name is not None:
            group.name = data.name
        await self.session.commit()
        return group

    async def delete(self, user: User, group_id: int) -> None:
        group = await self._get_owned(user, group_id)
        await self.groups.delete(group)
        await self.session.commit()

    async def add_track(self, user: User, group_id: int, track_id: int) -> Group:
        await self._get_owned(user, group_id)
        position = await self.groups.next_position(group_id)
        try:
            await self.groups.add_entry(
                GroupTrack(group_id=group_id, track_id=track_id, position=position)
            )
            await self.session.commit()
        except IntegrityError as error:
            await self.session.rollback()
            constraint = violated_constraint(error)
            if constraint == "pk_group_tracks":
                raise TrackAlreadyInGroupError from error
            if constraint == "fk_group_tracks_track_id_tracks":
                raise TrackNotFoundError from error
            raise
        return await self._get_owned(user, group_id, with_tracks=True)

    async def remove_track(self, user: User, group_id: int, track_id: int) -> None:
        await self._get_owned(user, group_id)
        entry = await self.groups.get_entry(group_id, track_id)
        if entry is None:
            raise TrackNotInGroupError
        await self.groups.delete_entry(entry)
        await self.session.commit()

    async def _get_owned(self, user: User, group_id: int, with_tracks: bool = False) -> Group:
        if with_tracks:
            group = await self.groups.get_with_tracks(group_id)
        else:
            group = await self.groups.get_by_id(group_id)
        if group is None or group.user_id != user.id:
            raise GroupNotFoundError
        return group
