import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import DUMMY_PASSWORD_HASH, password_needs_rehash, verify_password
from app.infrastructure.db.models import User
from app.modules.users.auth.entity import SessionRead
from app.modules.users.auth.exceptions import (
    AlreadyAuthenticatedError,
    InvalidCredentialsError,
    NotAuthenticatedError,
    SessionNotFoundError,
    WrongPasswordError,
)
from app.modules.users.auth.repository import SessionRepository
from app.modules.users.auth.types import ClientInfo, CurrentSession, SessionData
from app.modules.users.entity import UserCreate
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService

SESSION_TOUCH_INTERVAL = timedelta(minutes=5)


def _new_token() -> str:
    return secrets.token_urlsafe(32)


def _session_id(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _now() -> datetime:
    return datetime.now(UTC)


class AuthService:
    def __init__(self, session: AsyncSession, redis: Redis) -> None:
        self.db = session
        self.users = UserService(session)
        self.user_repository = UserRepository(session)
        self.sessions = SessionRepository(redis)
        self.ttl = timedelta(days=settings.session_ttl_days)

    async def register(
        self, data: UserCreate, client: ClientInfo, token: str | None = None
    ) -> tuple[User, str]:
        await self._ensure_anonymous(token)
        user = await self.users.create(data)
        return user, await self._start_session(user.id, client)

    async def login(
        self, email: str, password: str, client: ClientInfo, token: str | None = None
    ) -> tuple[User, str]:
        await self._ensure_anonymous(token)
        user = await self._authenticate(email, password)
        return user, await self._start_session(user.id, client)

    async def get_current(self, token: str) -> CurrentSession:
        session_id = _session_id(token)
        data = await self.sessions.get(session_id)
        if data is None:
            raise NotAuthenticatedError

        user = await self.user_repository.get_by_id(data.user_id)
        if user is None:
            await self.sessions.delete(session_id, data.user_id)
            raise NotAuthenticatedError

        now = _now()
        if now - data.last_seen > SESSION_TOUCH_INTERVAL:
            await self.sessions.touch(session_id, data.user_id, now, self.ttl)
        return CurrentSession(user=user, session_id=session_id)

    async def logout(self, current: CurrentSession) -> None:
        await self.sessions.delete(current.session_id, current.user.id)

    async def list_sessions(self, current: CurrentSession) -> list[SessionRead]:
        sessions = await self.sessions.list_for_user(current.user.id)
        result = [
            SessionRead(
                id=session_id,
                created_at=data.created_at,
                last_seen=data.last_seen,
                user_agent=data.user_agent,
                ip=data.ip,
                current=session_id == current.session_id,
            )
            for session_id, data in sessions.items()
        ]
        return sorted(result, key=lambda s: s.last_seen, reverse=True)

    async def revoke_session(self, current: CurrentSession, session_id: str) -> None:
        data = await self.sessions.get(session_id)
        if data is None or data.user_id != current.user.id:
            raise SessionNotFoundError
        await self.sessions.delete(session_id, data.user_id)

    async def revoke_other_sessions(self, current: CurrentSession) -> None:
        await self.sessions.delete_all(current.user.id, keep=current.session_id)

    async def change_password(
        self, current: CurrentSession, old_password: str, new_password: str, client: ClientInfo
    ) -> str:
        await self._check_password(current.user, old_password)
        await self.sessions.delete_all(current.user.id)
        await self.users.set_password(current.user, new_password)
        return await self._start_session(current.user.id, client)

    async def delete_account(self, current: CurrentSession, password: str) -> None:
        await self._check_password(current.user, password)
        await self.sessions.delete_all(current.user.id)
        await self.user_repository.delete(current.user)
        await self.db.commit()

    async def _ensure_anonymous(self, token: str | None) -> None:
        if not token:
            return
        try:
            await self.get_current(token)
        except NotAuthenticatedError:
            return
        raise AlreadyAuthenticatedError

    async def _authenticate(self, email: str, password: str) -> User:
        user = await self.users.find_by_email(email)
        if user is None:
            await verify_password(DUMMY_PASSWORD_HASH, password)
            raise InvalidCredentialsError
        if not await verify_password(user.password_hash, password):
            raise InvalidCredentialsError
        if password_needs_rehash(user.password_hash):
            await self.users.set_password(user, password)
        return user

    async def _check_password(self, user: User, password: str) -> None:
        if not await verify_password(user.password_hash, password):
            raise WrongPasswordError

    async def _start_session(self, user_id: int, client: ClientInfo) -> str:
        token = _new_token()
        now = _now()
        data = SessionData(
            user_id=user_id,
            created_at=now,
            last_seen=now,
            user_agent=client.user_agent,
            ip=client.ip,
        )
        await self.sessions.create(_session_id(token), data, self.ttl)
        return token
