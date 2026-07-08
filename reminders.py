"""Напоминания о визите через APScheduler."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import config
import db

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(timezone=config.TIMEZONE)
_TZ = ZoneInfo(config.TIMEZONE)


def _appointment_dt(date: str, time: str) -> datetime:
    return datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M").replace(tzinfo=_TZ)


async def _send_reminder(bot: Bot, booking_id: int) -> None:
    booking = await db.get_booking(booking_id)
    if not booking or booking["status"] != "active":
        return
    svc = config.SERVICES.get(booking["service_key"], {}).get(
        "title", booking["service_key"]
    )
    master = config.MASTERS.get(booking["master_key"], booking["master_key"])
    text = (
        "🔔 <b>Напоминание о записи</b>\n\n"
        f"Ждём вас сегодня в <b>{booking['time']}</b>!\n\n"
        f"{svc}\n"
        f"💈 Мастер: {master}\n"
        f"📍 {config.ADDRESS}\n\n"
        "До встречи в BarberShop «Классика»! ✂️"
    )
    try:
        await bot.send_message(booking["user_id"], text)
        await db.mark_reminded(booking_id)
    except Exception as e:  # noqa: BLE001
        logger.warning("Не удалось отправить напоминание #%s: %s", booking_id, e)


def schedule_reminder(bot: Bot, booking_id: int, date: str, time: str) -> None:
    """Поставить напоминание за REMINDER_MINUTES_BEFORE до визита."""
    run_at = _appointment_dt(date, time) - timedelta(
        minutes=config.REMINDER_MINUTES_BEFORE
    )
    now = datetime.now(_TZ)
    if run_at <= now:
        return  # слишком поздно — не напоминаем
    scheduler.add_job(
        _send_reminder,
        trigger="date",
        run_date=run_at,
        args=[bot, booking_id],
        id=f"reminder_{booking_id}",
        replace_existing=True,
        misfire_grace_time=3600,
    )
    logger.info("Напоминание #%s запланировано на %s", booking_id, run_at)


async def restore_reminders(bot: Bot) -> None:
    """Восстановить напоминания после перезапуска бота."""
    for b in await db.get_pending_reminders():
        schedule_reminder(bot, b["id"], b["date"], b["time"])
