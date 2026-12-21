import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.core.middleware import log_requests
from app.infrastructure.db.session import close_engine
from app.infrastructure.redis.session import close_redis, redis_client
from app.infrastructure.s3.session import ensure_buckets
from app.modules.albums.api import router as albums_router
from app.modules.artists.api import router as artists_router
from app.modules.genres.api import router as genres_router
from app.modules.playlists.api import router as playlists_router
from app.modules.tracks.api import router as tracks_router
from app.modules.users.api import router as users_router
from app.modules.users.auth.api import router as auth_router

setup_logging(settings.log_level)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    await redis_client.ping()
    await asyncio.to_thread(ensure_buckets)
    yield
    await close_redis()
    await close_engine()


app = FastAPI(lifespan=lifespan)
app.middleware("http")(log_requests)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_exception_handlers(app)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(artists_router)
app.include_router(albums_router)
app.include_router(genres_router)
app.include_router(tracks_router)
app.include_router(playlists_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
