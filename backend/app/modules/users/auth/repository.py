from datetime import datetime, timedelta

from redis.asyncio import Redis

from app.modules.users.auth.types import SessionData

SESSION_PREFIX = "session:"
USER_SESSIONS_PREFIX = "user_sessions:"

DELETE_ALL_SCRIPT = """
local ids = redis.call('SMEMBERS', KEYS[1])
for _, id in ipairs(ids) do
    if id ~= ARGV[1] then
        redis.call('DEL', ARGV[2] .. id)
        redis.call('SREM', KEYS[1], id)
    end
end
"""

TOUCH_SCRIPT = """
if redis.call('EXISTS', KEYS[1]) == 0 then
    return 0
end
redis.call('HSET', KEYS[1], 'last_seen', ARGV[1])
redis.call('EXPIRE', KEYS[1], ARGV[2])
redis.call('EXPIRE', KEYS[2], ARGV[2])
return 1
"""


def _session_key(session_id: str) -> str:
    return SESSION_PREFIX + session_id


def _user_key(user_id: int) -> str:
    return f"{USER_SESSIONS_PREFIX}{user_id}"


def _dump(data: SessionData) -> dict[str, str]:
    return {
        "user_id": str(data.user_id),
        "created_at": data.created_at.isoformat(),
        "last_seen": data.last_seen.isoformat(),
        "user_agent": data.user_agent,
        "ip": data.ip,
    }


def _load(raw: dict[str, str]) -> SessionData:
    return SessionData(
        user_id=int(raw["user_id"]),
        created_at=datetime.fromisoformat(raw["created_at"]),
        last_seen=datetime.fromisoformat(raw["last_seen"]),
        user_agent=raw["user_agent"],
        ip=raw["ip"],
    )


class SessionRepository:
    def __init__(self, redis: Redis) -> None:
        self.redis = redis
        self._delete_all = redis.register_script(DELETE_ALL_SCRIPT)
        self._touch = redis.register_script(TOUCH_SCRIPT)

    async def create(self, session_id: str, data: SessionData, ttl: timedelta) -> None:
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.hset(_session_key(session_id), mapping=_dump(data))
            pipe.expire(_session_key(session_id), ttl)
            pipe.sadd(_user_key(data.user_id), session_id)
            pipe.expire(_user_key(data.user_id), ttl)
            await pipe.execute()

    async def get(self, session_id: str) -> SessionData | None:
        raw = await self.redis.hgetall(_session_key(session_id))
        return _load(raw) if raw else None

    async def touch(
        self, session_id: str, user_id: int, last_seen: datetime, ttl: timedelta
    ) -> None:
        await self._touch(
            keys=[_session_key(session_id), _user_key(user_id)],
            args=[last_seen.isoformat(), int(ttl.total_seconds())],
        )

    async def list_for_user(self, user_id: int) -> dict[str, SessionData]:
        session_ids = await self.redis.smembers(_user_key(user_id))
        if not session_ids:
            return {}

        async with self.redis.pipeline(transaction=False) as pipe:
            for session_id in session_ids:
                pipe.hgetall(_session_key(session_id))
            raws = await pipe.execute()

        sessions = {sid: _load(raw) for sid, raw in zip(session_ids, raws) if raw}
        expired = session_ids - sessions.keys()
        if expired:
            await self.redis.srem(_user_key(user_id), *expired)
        return sessions

    async def delete(self, session_id: str, user_id: int) -> None:
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.delete(_session_key(session_id))
            pipe.srem(_user_key(user_id), session_id)
            await pipe.execute()

    async def delete_all(self, user_id: int, keep: str | None = None) -> None:
        await self._delete_all(keys=[_user_key(user_id)], args=[keep or "", SESSION_PREFIX])
