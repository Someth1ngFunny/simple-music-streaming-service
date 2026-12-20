from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.infrastructure.db.models import UserRole
from app.modules.users.entity import UserCreate, UserRead, UserUpdate


def test_create_normalizes_email_and_username():
    data = UserCreate(email="Den.Test@Example.COM", username="  den  ", password="password1")

    assert data.email == "den.test@example.com"
    assert data.username == "den"


@pytest.mark.parametrize(
    "fields",
    [
        {"email": "not-an-email", "username": "den", "password": "password1"},
        {"email": "a@b.co", "username": "de", "password": "password1"},
        {"email": "a@b.co", "username": "den", "password": "short"},
        {"email": "a@b.co", "username": "den", "password": "x" * 129},
    ],
)
def test_create_rejects_invalid_input(fields):
    with pytest.raises(ValidationError):
        UserCreate(**fields)


def test_update_has_no_role_or_password():
    data = UserUpdate.model_validate({"username": "new", "role": "admin", "password": "x"})

    assert data.model_dump(exclude_none=True) == {"username": "new"}


def test_read_does_not_expose_password_hash(make_user):
    user = make_user(role=UserRole.ADMIN)
    user.created_at = datetime.now(UTC)

    data = UserRead.model_validate(user, from_attributes=True).model_dump()

    assert "password_hash" not in data
    assert data["role"] == UserRole.ADMIN
