from fastapi import APIRouter

from app.modules.users.auth.dependencies import CurrentUserDep
from app.modules.users.dependencies import UserServiceDep
from app.modules.users.entity import UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
async def get_me(user: CurrentUserDep) -> UserRead:
    return UserRead.model_validate(user)


@router.patch("/me")
async def update_me(data: UserUpdate, user: CurrentUserDep, users: UserServiceDep) -> UserRead:
    return UserRead.model_validate(await users.update(user.id, data))
