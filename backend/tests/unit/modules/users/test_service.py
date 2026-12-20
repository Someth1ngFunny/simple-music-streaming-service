from unittest.mock import AsyncMock

import pytest
from sqlalchemy.exc import IntegrityError

from app.modules.users.entity import UserCreate, UserUpdate
from app.modules.users.exceptions import EmailAlreadyTakenError, UserNotFoundError
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService


@pytest.fixture
def service(session) -> UserService:
    service = UserService(session)
    service.users = AsyncMock(spec=UserRepository)
    return service


async def test_get_missing_user_raises(service):
    service.users.get_by_id.return_value = None

    with pytest.raises(UserNotFoundError):
        await service.get(1)


async def test_create_hashes_password_and_commits(service, session):
    service.users.add.side_effect = lambda user: user

    user = await service.create(
        UserCreate(email="a@b.co", username="den", password="password1")
    )

    assert user.password_hash.startswith("$argon2id$")
    session.commit.assert_awaited_once()


async def test_create_with_taken_email_raises_conflict(service, session, integrity_error):
    service.users.add.side_effect = integrity_error("uq_users_email")

    with pytest.raises(EmailAlreadyTakenError):
        await service.create(UserCreate(email="a@b.co", username="den", password="password1"))
    session.rollback.assert_awaited_once()


async def test_create_reraises_other_integrity_errors(service, integrity_error):
    service.users.add.side_effect = integrity_error("some_other_constraint")

    with pytest.raises(IntegrityError):
        await service.create(UserCreate(email="a@b.co", username="den", password="password1"))


async def test_update_changes_only_given_fields(service, make_user):
    user = make_user()
    service.users.get_by_id.return_value = user

    await service.update(user.id, UserUpdate(username="renamed"))

    assert user.username == "renamed"
    assert user.email == "user1@example.com"
