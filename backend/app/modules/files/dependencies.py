from typing import Annotated

from botocore.client import BaseClient
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.session import get_session
from app.infrastructure.s3.session import s3_client, s3_presign_client
from app.modules.files.service import FileService


def get_s3() -> BaseClient:
    return s3_client


def get_s3_presign() -> BaseClient:
    return s3_presign_client


def get_file_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    s3: Annotated[BaseClient, Depends(get_s3)],
    s3_presign: Annotated[BaseClient, Depends(get_s3_presign)],
) -> FileService:
    return FileService(session, s3, s3_presign)


FileServiceDep = Annotated[FileService, Depends(get_file_service)]
