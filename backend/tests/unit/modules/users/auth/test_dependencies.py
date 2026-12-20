import pytest

from app.infrastructure.db.models import UserRole
from app.modules.users.auth.dependencies import require_roles
from app.modules.users.auth.exceptions import PermissionDeniedError


async def test_role_check_lets_allowed_role_through(make_user):
    admin = make_user(role=UserRole.ADMIN)

    assert await require_roles(UserRole.ADMIN)(admin) is admin


async def test_role_check_rejects_other_roles(make_user):
    with pytest.raises(PermissionDeniedError):
        await require_roles(UserRole.ADMIN)(make_user(role=UserRole.USER))
