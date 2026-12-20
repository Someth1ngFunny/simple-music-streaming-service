from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_session
from app.modules.playlists.service import PlaylistService
from app.modules.tracks.dependencies import TrackServiceDep


def get_playlist_service(
    session: Annotated[AsyncSession, Depends(get_session)], tracks: TrackServiceDep
) -> PlaylistService:
    return PlaylistService(session, tracks)


PlaylistServiceDep = Annotated[PlaylistService, Depends(get_playlist_service)]
