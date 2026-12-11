from typing import Any
import aiosqlite
from schemas import RecordCreate

DB_NAME: str = "finance.db"


async def init_db() -> None:
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                type TEXT NOT NULL,
                date TEXT NOT NULL,
                category TEXT NOT NULL
            )
            """
        )
        await db.commit()


async def insert_record(record: RecordCreate) -> dict[str, Any]:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            """
            INSERT INTO records (title, amount, type, date, category)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                record.title,
                record.amount,
                record.type,
                record.date.isoformat(),
                record.category,
            ),
        )
        await db.commit()
        new_id: int | None = cursor.lastrowid
        return {
            "id": new_id,
            "title": record.title,
            "amount": record.amount,
            "type": record.type,
            "date": record.date,
            "category": record.category,
        }


async def fetch_all_records() -> list[dict[str, Any]]:
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT id, title, amount, type, date, category FROM records"
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def fetch_record_by_id(record_id: int) -> dict[str, Any] | None:
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT id, title, amount, type, date, category FROM records WHERE id = ?",
            (record_id,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def delete_record_by_id(record_id: int) -> bool:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "DELETE FROM records WHERE id = ?",
            (record_id,),
        )
        await db.commit()
        return cursor.rowcount > 0