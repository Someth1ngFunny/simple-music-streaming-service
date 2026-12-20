from redis.asyncio import BlockingConnectionPool, Redis

from app.core.config import settings

pool = BlockingConnectionPool(
    host=settings.redis_host,
    port=settings.redis_port,
    password=settings.redis_password.get_secret_value(),
    db=settings.redis_db,
    max_connections=settings.redis_max_connections,
    timeout=5,
    health_check_interval=30,
    decode_responses=True,
)

redis_client = Redis(connection_pool=pool)


async def close_redis() -> None:
    await pool.aclose()
