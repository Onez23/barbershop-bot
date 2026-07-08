"""Построение inline-клавиатур."""
from __future__ import annotations

from datetime import date, datetime, timedelta

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config
from callbacks import (
    Confirm,
    Menu,
    MyBooking,
    SelectDate,
    SelectMaster,
    SelectService,
    SelectTime,
)

_WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
_MONTHS = [
    "янв", "фев", "мар", "апр", "май", "июн",
    "июл", "авг", "сен", "окт", "ноя", "дек",
]


def main_menu() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="✂️ Записаться", callback_data=Menu(action="book"))
    kb.button(text="💈 Услуги и цены", callback_data=Menu(action="services"))
    kb.button(text="📍 Адрес и часы", callback_data=Menu(action="address"))
    kb.button(text="📅 Мои записи", callback_data=Menu(action="my_bookings"))
    kb.adjust(1, 2, 1)
    return kb.as_markup()


def services_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for key, svc in config.SERVICES.items():
        kb.button(
            text=f"{svc['title']} — {config.CURRENCY}{svc['price']}",
            callback_data=SelectService(key=key),
        )
    kb.button(text="⬅️ Назад", callback_data=Menu(action="home"))
    kb.adjust(1)
    return kb.as_markup()


def masters_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for key, name in config.MASTERS.items():
        kb.button(text=f"💈 {name}", callback_data=SelectMaster(key=key))
    kb.button(text="⬅️ Назад", callback_data=Menu(action="book"))
    kb.adjust(1)
    return kb.as_markup()


def dates_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    today = date.today()
    for i in range(config.DAYS_AHEAD):
        d = today + timedelta(days=i)
        if i == 0:
            label = f"Сегодня, {d.day} {_MONTHS[d.month - 1]}"
        elif i == 1:
            label = f"Завтра, {d.day} {_MONTHS[d.month - 1]}"
        else:
            label = f"{_WEEKDAYS[d.weekday()]}, {d.day} {_MONTHS[d.month - 1]}"
        kb.button(text=label, callback_data=SelectDate(value=d.isoformat()))
    kb.button(text="⬅️ Назад", callback_data=Menu(action="to_masters"))
    kb.adjust(1)
    return kb.as_markup()


def all_slots() -> list[str]:
    return [
        f"{h:02d}:00"
        for h in range(config.OPEN_HOUR, config.CLOSE_HOUR, config.SLOT_STEP_HOURS)
    ]


def times_kb(day: str, taken: set[str]) -> InlineKeyboardMarkup:
    """Сетка слотов; занятые/прошедшие показываются как ❌ (неактивные)."""
    kb = InlineKeyboardBuilder()
    now = datetime.now()
    is_today = day == date.today().isoformat()
    for slot in all_slots():
        past = is_today and datetime.strptime(
            f"{day} {slot}", "%Y-%m-%d %H:%M"
        ) <= now
        if slot in taken or past:
            kb.button(text=f"❌ {slot}", callback_data=Menu(action="noop"))
        else:
            kb.button(text=f"🕐 {slot}", callback_data=SelectTime(value=slot))
    kb.button(text="⬅️ Назад", callback_data=Menu(action="to_dates"))
    kb.adjust(3)
    return kb.as_markup()


def confirm_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Подтвердить", callback_data=Confirm(action="yes"))
    kb.button(text="❌ Отменить", callback_data=Confirm(action="no"))
    kb.adjust(2)
    return kb.as_markup()


def back_home_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="⬅️ В меню", callback_data=Menu(action="home"))
    return kb.as_markup()


def my_bookings_kb(bookings: list[dict]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for b in bookings:
        svc = config.SERVICES.get(b["service_key"], {}).get("title", b["service_key"])
        kb.button(
            text=f"❌ Отменить {b['date']} {b['time']} ({svc})",
            callback_data=MyBooking(action="cancel", booking_id=b["id"]),
        )
    kb.button(text="⬅️ В меню", callback_data=Menu(action="home"))
    kb.adjust(1)
    return kb.as_markup()
