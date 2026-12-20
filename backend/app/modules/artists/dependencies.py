from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_session
from app.modules.artists.service import ArtistService
from app.modules.files.dependencies import FileServiceDep


def get_artist_service(
    session: Annotated[AsyncSession, Depends(get_session)], files: FileServiceDep
) -> ArtistService:
    return ArtistService(session, files)


ArtistServiceDep = Annotated[ArtistService, Depends(get_artist_service)]
