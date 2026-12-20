from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.infrastructure.db.errors import violated_constraint
from app.infrastructure.db.models import User
from app.modules.users.entity import UserCreate, UserUpdate
from app.modules.users.exceptions import EmailAlreadyTakenError, UserNotFoundError
from app.modules.users.repository import UserRepository


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)

    async def get(self, user_id: int) -> User:
        user = await self.users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError
        return user

    async def find_by_email(self, email: str) -> User | None:
        return await self.users.get_by_email(email)

    async def create(self, data: UserCreate) -> User:
        user = User(
            email=data.email,
            username=data.username,
            password_hash=await hash_password(data.password),
        )
        async with self._unique_email():
            await self.users.add(user)
            await self.session.commit()
        return user

    async def update(self, user_id: int, data: UserUpdate) -> User:
        user = await self.get(user_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(user, field, value)
        async with self._unique_email():
            await self.session.commit()
        return user

    async def set_password(self, user: User, password: str) -> None:
        user.password_hash = await hash_password(password)
        await self.session.commit()

    @asynccontextmanager
    async def _unique_email(self) -> AsyncGenerator[None]:
        try:
            yield
        except IntegrityError as error:
            await self.session.rollback()
            if violated_constraint(error) == "uq_users_email":
                raise EmailAlreadyTakenError from error
            raise
