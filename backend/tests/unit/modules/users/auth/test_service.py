from unittest.mock import AsyncMock

import pytest
from fakeredis import FakeAsyncRedis

from app.core.security import hash_password
from app.modules.users.auth.exceptions import (
    AlreadyAuthenticatedError,
    InvalidCredentialsError,
    NotAuthenticatedError,
    SessionNotFoundError,
    WrongPasswordError,
)
from app.modules.users.auth.service import AuthService
from app.modules.users.auth.types import ClientInfo
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService

CLIENT = ClientInfo(user_agent="pytest", ip="127.0.0.1")


@pytest.fixture
async def redis():
    client = FakeAsyncRedis(decode_responses=True)
    yield client
    await client.aclose()


@pytest.fixture
async def user(make_user):
    user = make_user()
    user.password_hash = await hash_password("password1")
    return user


@pytest.fixture
def service(session, redis, user) -> AuthService:
    service = AuthService(session, redis)
    service.users = AsyncMock(spec=UserService)
    service.users.find_by_email.side_effect = lambda email: user if email == user.email else None
    service.user_repository = AsyncMock(spec=UserRepository)
    service.user_repository.get_by_id.side_effect = lambda user_id: user if user_id == user.id else None
    return service


async def test_login_returns_token_that_authenticates(service, user):
    logged_in, token = await service.login(user.email, "password1", CLIENT)

    current = await service.get_current(token)

    assert logged_in is user
    assert current.user is user


async def test_login_with_wrong_password_fails(service, user):
    with pytest.raises(InvalidCredentialsError):
        await service.login(user.email, "wrong-password", CLIENT)


async def test_login_with_unknown_email_fails_the_same_way(service):
    with pytest.raises(InvalidCredentialsError):
        await service.login("nobody@example.com", "password1", CLIENT)


async def test_login_with_live_session_is_rejected(service, user):
    _, token = await service.login(user.email, "password1", CLIENT)

    with pytest.raises(AlreadyAuthenticatedError):
        await service.login(user.email, "password1", CLIENT, token)


async def test_login_with_garbage_cookie_is_allowed(service, user):
    _, token = await service.login(user.email, "password1", CLIENT, "garbage")

    assert token


async def test_unknown_token_is_not_authenticated(service):
    with pytest.raises(NotAuthenticatedError):
        await service.get_current("unknown-token")


async def test_session_of_deleted_user_is_removed(service, user):
    _, token = await service.login(user.email, "password1", CLIENT)
    service.user_repository.get_by_id.side_effect = None
    service.user_repository.get_by_id.return_value = None

    with pytest.raises(NotAuthenticatedError):
        await service.get_current(token)
    assert await service.sessions.list_for_user(user.id) == {}


async def test_logout_kills_only_current_session(service, user):
    _, first = await service.login(user.email, "password1", CLIENT)
    _, second = await service.login(user.email, "password1", CLIENT)

    await service.logout(await service.get_current(first))

    with pytest.raises(NotAuthenticatedError):
        await service.get_current(first)
    assert (await service.get_current(second)).user is user


async def test_revoke_other_sessions_keeps_current(service, user):
    _, first = await service.login(user.email, "password1", CLIENT)
    _, second = await service.login(user.email, "password1", CLIENT)
    current = await service.get_current(first)

    await service.revoke_other_sessions(current)

    sessions = await service.list_sessions(current)
    assert [s.id for s in sessions] == [current.session_id]
    assert sessions[0].current is True
    with pytest.raises(NotAuthenticatedError):
        await service.get_current(second)


async def test_cannot_revoke_foreign_session(service, user, make_user):
    _, token = await service.login(user.email, "password1", CLIENT)
    current = await service.get_current(token)
    stranger = type(current)(user=make_user(user_id=2), session_id="x")

    with pytest.raises(SessionNotFoundError):
        await service.revoke_session(stranger, current.session_id)


async def test_change_password_needs_old_password(service, user):
    _, token = await service.login(user.email, "password1", CLIENT)

    with pytest.raises(WrongPasswordError):
        await service.change_password(await service.get_current(token), "wrong", "password2", CLIENT)


async def test_change_password_rotates_all_sessions(service, user):
    _, token = await service.login(user.email, "password1", CLIENT)

    new_token = await service.change_password(
        await service.get_current(token), "password1", "password2", CLIENT
    )

    service.users.set_password.assert_awaited_once_with(user, "password2")
    with pytest.raises(NotAuthenticatedError):
        await service.get_current(token)
    assert (await service.get_current(new_token)).user is user


async def test_delete_account_removes_sessions_and_user(service, user, session):
    _, token = await service.login(user.email, "password1", CLIENT)

    await service.delete_account(await service.get_current(token), "password1")

    service.user_repository.delete.assert_awaited_once_with(user)
    session.commit.assert_awaited()
    assert await service.sessions.list_for_user(user.id) == {}
