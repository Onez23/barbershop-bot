"""Слой хранения записей на SQLite (aiosqlite)."""
from __future__ import annotations

from datetime import datetime, date as date_cls

import aiosqlite

DB_PATH = "barbershop.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS bookings (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    username    TEXT,
    name        TEXT NOT NULL,
    service_key TEXT NOT NULL,
    master_key  TEXT NOT NULL,
    date        TEXT NOT NULL,   -- YYYY-MM-DD
    time        TEXT NOT NULL,   -- HH:MM
    status      TEXT NOT NULL DEFAULT 'active',  -- active | cancelled
    reminded    INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT NOT NULL
);
"""


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(_SCHEMA)
        await db.commit()


async def add_booking(
    *,
    user_id: int,
    username: str | None,
    name: str,
    service_key: str,
    master_key: str,
    date: str,
    time: str,
) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """INSERT INTO bookings
               (user_id, username, name, service_key, master_key, date, time, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                user_id,
                username,
                name,
                service_key,
                master_key,
                date,
                time,
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        await db.commit()
        return cur.lastrowid


async def get_taken_slots(master_key: str, date: str) -> set[str]:
    """Занятые слоты (HH:MM) конкретного мастера на дату."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """SELECT time FROM bookings
               WHERE master_key = ? AND date = ? AND status = 'active'""",
            (master_key, date),
        )
        rows = await cur.fetchall()
    return {r[0] for r in rows}


async def get_user_bookings(user_id: int) -> list[dict]:
    """Активные записи пользователя, начиная с сегодняшнего дня."""
    today = date_cls.today().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            """SELECT * FROM bookings
               WHERE user_id = ? AND status = 'active' AND date >= ?
               ORDER BY date, time""",
            (user_id, today),
        )
        rows = await cur.fetchall()
    return [dict(r) for r in rows]


async def get_booking(booking_id: int) -> dict | None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,))
        row = await cur.fetchone()
    return dict(row) if row else None


async def cancel_booking(booking_id: int, user_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """UPDATE bookings SET status = 'cancelled'
               WHERE id = ? AND user_id = ? AND status = 'active'""",
            (booking_id, user_id),
        )
        await db.commit()
        return cur.rowcount > 0


async def mark_reminded(booking_id: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE bookings SET reminded = 1 WHERE id = ?", (booking_id,))
        await db.commit()


async def get_pending_reminders() -> list[dict]:
    """Активные будущие записи, по которым напоминание ещё не отправлено."""
    today = date_cls.today().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            """SELECT * FROM bookings
               WHERE status = 'active' AND reminded = 0 AND date >= ?""",
            (today,),
        )
        rows = await cur.fetchall()
    return [dict(r) for r in rows]
