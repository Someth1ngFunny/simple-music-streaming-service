from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field

from app.modules.users.entity import Email, Password

AnyPassword = Annotated[str, Field(max_length=128)]


class LoginRequest(BaseModel):
    email: Email
    password: AnyPassword


class PasswordChange(BaseModel):
    old_password: AnyPassword
    new_password: Password


class AccountDelete(BaseModel):
    password: AnyPassword


class SessionRead(BaseModel):
    id: str
    created_at: datetime
    last_seen: datetime
    user_agent: str
    ip: str
    current: bool
