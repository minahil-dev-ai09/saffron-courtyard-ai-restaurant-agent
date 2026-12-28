import asyncio
from sqlalchemy import text
from src.database import create_database_manager

async def main():
    db = create_database_manager()
    try:
        async with db.engine.connect() as conn:
            result = await conn.execute(text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'reservations'
                ORDER BY ordinal_position
            """))
            columns = [row[0] for row in result]
            print("Reservations table columns:")
            print(columns)
            print("\ntable_no exists:", "table_no" in columns)
    finally:
        await db.close()

asyncio.run(main())
