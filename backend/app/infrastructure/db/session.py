"""Database connection: one engine (connection pool) + a session factory.

engine          - created once per process; keeps a pool of open connections.
SessionFactory  - makes a new AsyncSession; one session = one unit of work
                  (usually one HTTP request), it borrows a connection from the pool.
get_session     - FastAPI dependency: gives a session to a route, closes it after.
"""

from collections.abc import AsyncGenerator

from sqlalchemy import URL
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=settings.postgres_user,
    password=settings.postgres_password.get_secret_value(),
    host=settings.postgres_host,
    port=settings.postgres_port,
    database=settings.postgres_db,
)

engine = create_async_engine(
    database_url,
    echo=settings.db_echo,
    pool_size=settings.db_pool_size,
    pool_pre_ping=True,
)

SessionFactory = async_sessionmaker(
    engine,
    expire_on_commit=False,
)


async def get_session() -> AsyncGenerator[AsyncSession]:
    """FastAPI dependency: `session: AsyncSession = Depends(get_session)`.

    Does not commit: the service decides when the unit of work is done
    and calls `await session.commit()`. If the request fails before that,
    closing the session rolls the transaction back.
    """
    async with SessionFactory() as session:
        yield session


async def close_engine() -> None:
    """Close all pooled connections. Call on app shutdown (lifespan)."""
    await engine.dispose()
