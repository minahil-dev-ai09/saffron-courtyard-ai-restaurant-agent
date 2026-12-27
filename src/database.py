
"""Async database connection and session management."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.settings import get_settings


class DatabaseManager:
    """Manages asynchronous PostgreSQL connections and sessions."""

    def __init__(self, database_url: str) -> None:
        self.engine = create_async_engine(
            database_url,
            pool_pre_ping=True,
            echo=False,
        )

        self.session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        """Provide a database session."""
        async with self.session_factory() as session:
            yield session

    async def close(self) -> None:
        """Close the database connection pool."""
        await self.engine.dispose()


def create_database_manager() -> DatabaseManager:
    """Create a database manager using application settings."""
    settings = get_settings()
    return DatabaseManager(settings.database_url)
