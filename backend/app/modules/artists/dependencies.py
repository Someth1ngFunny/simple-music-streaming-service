from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_session
from app.modules.artists.service import ArtistService


def get_artist_service(session: Annotated[AsyncSession, Depends(get_session)]) -> ArtistService:
    return ArtistService(session)


ArtistServiceDep = Annotated[ArtistService, Depends(get_artist_service)]
