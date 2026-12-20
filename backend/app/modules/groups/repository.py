from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.infrastructure.db.models import Group, GroupTrack


class GroupRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, group_id: int) -> Group | None:
        return await self.session.get(Group, group_id)

    async def get_with_tracks(self, group_id: int) -> Group | None:
        return await self.session.scalar(
            select(Group)
            .where(Group.id == group_id)
            .options(selectinload(Group.tracks).selectinload(GroupTrack.track))
            .execution_options(populate_existing=True)
        )

    async def list_for_user(self, user_id: int, limit: int, offset: int) -> Sequence[Group]:
        query = (
            select(Group)
            .where(Group.user_id == user_id)
            .order_by(Group.created_at.desc(), Group.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return (await self.session.scalars(query)).all()

    async def add(self, group: Group) -> Group:
        self.session.add(group)
        await self.session.flush()
        return group

    async def delete(self, group: Group) -> None:
        await self.session.delete(group)

    async def get_entry(self, group_id: int, track_id: int) -> GroupTrack | None:
        return await self.session.get(GroupTrack, (group_id, track_id))

    async def next_position(self, group_id: int) -> int:
        return await self.session.scalar(
            select(func.coalesce(func.max(GroupTrack.position), -1) + 1).where(
                GroupTrack.group_id == group_id
            )
        )

    async def add_entry(self, entry: GroupTrack) -> GroupTrack:
        self.session.add(entry)
        await self.session.flush()
        return entry

    async def delete_entry(self, entry: GroupTrack) -> None:
        await self.session.delete(entry)
