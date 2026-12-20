from dataclasses import dataclass
from datetime import datetime

from app.infrastructure.db.models import User


@dataclass(frozen=True)
class ClientInfo:
    user_agent: str
    ip: str


@dataclass(frozen=True)
class SessionData:
    user_id: int
    created_at: datetime
    last_seen: datetime
    user_agent: str
    ip: str


@dataclass(frozen=True)
class CurrentSession:
    user: User
    session_id: str
