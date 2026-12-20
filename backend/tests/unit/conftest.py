import io
import struct
import wave
from collections.abc import Callable
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.models import User, UserRole
from app.modules.files.service import FileService


@pytest.fixture
def session() -> AsyncMock:
    return AsyncMock(spec=AsyncSession)


@pytest.fixture
def files() -> AsyncMock:
    return AsyncMock(spec=FileService)


@pytest.fixture
def integrity_error() -> Callable[[str], IntegrityError]:
    def make(constraint: str) -> IntegrityError:
        orig = SimpleNamespace(diag=SimpleNamespace(constraint_name=constraint))
        return IntegrityError("INSERT ...", {}, orig)

    return make


@pytest.fixture
def make_user() -> Callable[..., User]:
    def make(user_id: int = 1, role: UserRole = UserRole.USER) -> User:
        return User(
            id=user_id,
            email=f"user{user_id}@example.com",
            username=f"user{user_id}",
            password_hash="hash",
            role=role,
        )

    return make


@pytest.fixture
def wav_bytes() -> Callable[[float], bytes]:
    def make(seconds: float) -> bytes:
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(8000)
            audio.writeframes(struct.pack("<h", 0) * int(8000 * seconds))
        return buffer.getvalue()

    return make
