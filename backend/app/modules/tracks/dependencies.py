from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_session
from app.modules.files.dependencies import FileServiceDep
from app.modules.tracks.service import TrackService


def get_track_service(
    session: Annotated[AsyncSession, Depends(get_session)], files: FileServiceDep
) -> TrackService:
    return TrackService(session, files)


TrackServiceDep = Annotated[TrackService, Depends(get_track_service)]
