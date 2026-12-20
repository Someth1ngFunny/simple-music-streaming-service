from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Cookie, Depends, Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.models import User, UserRole
from app.infrastructure.db.session import get_session
from app.infrastructure.redis.session import redis_client
from app.modules.users.auth.exceptions import NotAuthenticatedError, PermissionDeniedError
from app.modules.users.auth.service import AuthService
from app.modules.users.auth.types import ClientInfo, CurrentSession

SESSION_COOKIE = "session"

SessionTokenDep = Annotated[str | None, Cookie(alias=SESSION_COOKIE)]


def get_redis() -> Redis:
    return redis_client


def get_auth_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> AuthService:
    return AuthService(session, redis)


def get_client_info(request: Request) -> ClientInfo:
    return ClientInfo(
        user_agent=request.headers.get("user-agent", "")[:255],
        ip=request.client.host if request.client else "",
    )


async def get_current_session(
    auth: Annotated[AuthService, Depends(get_auth_service)],
    token: SessionTokenDep = None,
) -> CurrentSession:
    if not token:
        raise NotAuthenticatedError
    return await auth.get_current(token)


async def get_current_user(
    current: Annotated[CurrentSession, Depends(get_current_session)],
) -> User:
    return current.user


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
ClientInfoDep = Annotated[ClientInfo, Depends(get_client_info)]
CurrentSessionDep = Annotated[CurrentSession, Depends(get_current_session)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]


def require_roles(*roles: UserRole) -> Callable[[User], Awaitable[User]]:
    async def dependency(user: CurrentUserDep) -> User:
        if user.role not in roles:
            raise PermissionDeniedError
        return user

    return dependency


AdminDep = Annotated[User, Depends(require_roles(UserRole.ADMIN))]
