from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_session
from app.modules.albums.service import AlbumService
from app.modules.files.dependencies import FileServiceDep


def get_album_service(
    session: Annotated[AsyncSession, Depends(get_session)], files: FileServiceDep
) -> AlbumService:
    return AlbumService(session, files)


AlbumServiceDep = Annotated[AlbumService, Depends(get_album_service)]
