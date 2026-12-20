from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_session
from app.modules.playlists.service import PlaylistService


def get_playlist_service(session: Annotated[AsyncSession, Depends(get_session)]) -> PlaylistService:
    return PlaylistService(session)


PlaylistServiceDep = Annotated[PlaylistService, Depends(get_playlist_service)]
