
import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from src.settings import get_settings


async def main():
    settings = get_settings()

    url = settings.database_url

    if url.startswith("postgresql://"):
        url = url.replace(
            "postgresql://",
            "postgresql+asyncpg://",
            1,
        )

    engine = create_async_engine(
        url,
        pool_pre_ping=True,
    )

    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT current_database(), version()")
            )

            database, version = result.one()

            print("SUCCESS! PostgreSQL connected.")
            print("Database:", database)
            print("Version:", version.split(",")[0])

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
