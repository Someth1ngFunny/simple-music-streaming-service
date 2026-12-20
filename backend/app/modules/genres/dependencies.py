from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_session
from app.modules.genres.service import GenreService


def get_genre_service(session: Annotated[AsyncSession, Depends(get_session)]) -> GenreService:
    return GenreService(session)


GenreServiceDep = Annotated[GenreService, Depends(get_genre_service)]
