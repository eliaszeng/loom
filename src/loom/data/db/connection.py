"""Async database connection management with SQLAlchemy."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from loom.data.db.orm_models import Base


class Database:
    """Manages SQLAlchemy async engine and session lifecycle.

    Args:
        db_url: SQLAlchemy database URL (e.g. "sqlite+aiosqlite:///data/loom.db").
    """

    def __init__(self, db_url: str) -> None:
        self._engine = create_async_engine(db_url, echo=False)
        self._session_factory = async_sessionmaker(
            self._engine, class_=AsyncSession, expire_on_commit=False
        )

    async def init_db(self) -> None:
        """Create all tables defined in the ORM models."""
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Yield an async session as a context manager.

        Yields:
            AsyncSession: A database session.
        """
        async with self._session_factory() as session:
            yield session

    async def close(self) -> None:
        """Dispose of the database engine."""
        await self._engine.dispose()
