import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.exception_handlers import register_exception_handlers
from app.infrastructure.db.session import close_engine
from app.infrastructure.redis.session import close_redis, redis_client
from app.infrastructure.s3.session import ensure_bucket


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    await redis_client.ping()
    await asyncio.to_thread(ensure_bucket)
    yield
    await close_redis()
    await close_engine()


app = FastAPI(lifespan=lifespan)
register_exception_handlers(app)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
