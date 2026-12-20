from fastapi import APIRouter, Response, status

from app.core.config import settings
from app.modules.users.auth.dependencies import (
    SESSION_COOKIE,
    AuthServiceDep,
    ClientInfoDep,
    CurrentSessionDep,
    SessionTokenDep,
)
from app.modules.users.auth.entity import AccountDelete, LoginRequest, PasswordChange, SessionRead
from app.modules.users.entity import UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=settings.session_ttl_days * 24 * 60 * 60,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
    )


def _clear_session_cookie(response: Response) -> None:
    response.delete_cookie(
        SESSION_COOKIE,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    data: UserCreate,
    response: Response,
    auth: AuthServiceDep,
    client: ClientInfoDep,
    current_token: SessionTokenDep = None,
) -> UserRead:
    user, token = await auth.register(data, client, current_token)
    _set_session_cookie(response, token)
    return UserRead.model_validate(user)


@router.post("/sessions")
async def login(
    data: LoginRequest,
    response: Response,
    auth: AuthServiceDep,
    client: ClientInfoDep,
    current_token: SessionTokenDep = None,
) -> UserRead:
    user, token = await auth.login(data.email, data.password, client, current_token)
    _set_session_cookie(response, token)
    return UserRead.model_validate(user)


@router.get("/sessions")
async def list_sessions(auth: AuthServiceDep, current: CurrentSessionDep) -> list[SessionRead]:
    return await auth.list_sessions(current)


@router.delete("/sessions/current", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response, auth: AuthServiceDep, current: CurrentSessionDep) -> None:
    await auth.logout(current)
    _clear_session_cookie(response)


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_session(
    session_id: str, auth: AuthServiceDep, current: CurrentSessionDep
) -> None:
    await auth.revoke_session(current, session_id)


@router.delete("/sessions", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_other_sessions(auth: AuthServiceDep, current: CurrentSessionDep) -> None:
    await auth.revoke_other_sessions(current)


@router.put("/password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    data: PasswordChange,
    response: Response,
    auth: AuthServiceDep,
    current: CurrentSessionDep,
    client: ClientInfoDep,
) -> None:
    token = await auth.change_password(current, data.old_password, data.new_password, client)
    _set_session_cookie(response, token)


@router.delete("/account", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    data: AccountDelete, response: Response, auth: AuthServiceDep, current: CurrentSessionDep
) -> None:
    await auth.delete_account(current, data.password)
    _clear_session_cookie(response)
