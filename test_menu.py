
import asyncio

from src.database import create_database_manager
from src.models import MenuItem
from sqlalchemy import select


async def main():
    db = create_database_manager()

    try:
        async with db.session() as session:
            result = await session.execute(
                select(MenuItem).limit(10)
            )

            items = result.scalars().all()

            print("\n--- RESTAURANT MENU ---")

            if not items:
                print("No menu items found. Your menu table is empty.")

            for item in items:
                print(
                    f"{item.name} | "
                    f"{item.category} | "
                    f"Rs. {item.price} | "
                    f"Available: {item.is_available}"
                )

    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
