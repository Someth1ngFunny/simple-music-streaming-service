from datetime import UTC, datetime, timedelta

import pytest
from fakeredis import FakeAsyncRedis

from app.modules.users.auth.repository import SessionRepository
from app.modules.users.auth.types import SessionData

TTL = timedelta(days=30)


def session_data(user_id: int = 1) -> SessionData:
    now = datetime.now(UTC)
    return SessionData(user_id=user_id, created_at=now, last_seen=now, user_agent="ua", ip="1.2.3.4")


@pytest.fixture
async def redis():
    client = FakeAsyncRedis(decode_responses=True)
    yield client
    await client.aclose()


@pytest.fixture
def repository(redis) -> SessionRepository:
    return SessionRepository(redis)


async def test_create_and_get(repository, redis):
    await repository.create("s1", session_data(), TTL)

    assert (await repository.get("s1")).user_id == 1
    assert await redis.smembers("user_sessions:1") == {"s1"}
    assert await redis.ttl("session:s1") > 0


async def test_get_missing_returns_none(repository):
    assert await repository.get("missing") is None


async def test_touch_does_not_recreate_deleted_session(repository, redis):
    await repository.touch("gone", 1, datetime.now(UTC), TTL)

    assert await redis.exists("session:gone") == 0


async def test_touch_updates_last_seen(repository):
    await repository.create("s1", session_data(), TTL)
    later = datetime.now(UTC) + timedelta(hours=1)

    await repository.touch("s1", 1, later, TTL)

    assert (await repository.get("s1")).last_seen == later


async def test_list_cleans_up_expired_ids(repository, redis):
    await repository.create("alive", session_data(), TTL)
    await repository.create("expired", session_data(), TTL)
    await redis.delete("session:expired")

    sessions = await repository.list_for_user(1)

    assert set(sessions) == {"alive"}
    assert await redis.smembers("user_sessions:1") == {"alive"}


async def test_delete_removes_key_and_index(repository, redis):
    await repository.create("s1", session_data(), TTL)

    await repository.delete("s1", 1)

    assert await repository.get("s1") is None
    assert await redis.smembers("user_sessions:1") == set()


async def test_delete_all_keeps_one_session(repository):
    for session_id in ("a", "b", "c"):
        await repository.create(session_id, session_data(), TTL)
    await repository.create("other-user", session_data(user_id=2), TTL)

    await repository.delete_all(1, keep="b")

    assert set(await repository.list_for_user(1)) == {"b"}
    assert await repository.get("other-user") is not None
