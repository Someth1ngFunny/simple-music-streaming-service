from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.models import File


class FileRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, file_id: int) -> File | None:
        return await self.session.get(File, file_id)

    async def get_by_location(self, bucket: str, key: str) -> File | None:
        return await self.session.scalar(
            select(File).where(File.bucket == bucket, File.key == key)
        )

    async def add(self, file: File) -> File:
        self.session.add(file)
        await self.session.flush()
        return file

    async def delete(self, file: File) -> None:
        await self.session.delete(file)
