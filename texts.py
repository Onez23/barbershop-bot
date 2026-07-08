"""Тексты сообщений и хелперы форматирования."""
from __future__ import annotations

from datetime import date

import config

WELCOME = (
    "👋 Добро пожаловать в <b>BarberShop «Классика»</b>!\n\n"
    "Здесь можно:\n"
    "✂️ Записаться на стрижку, бритьё или уход за бородой\n"
    "📅 Выбрать удобное время и мастера\n"
    "🔔 Получить напоминание перед визитом\n"
    "📍 Узнать адрес и часы работы\n\n"
    "Жми «✂️ Записаться», чтобы выбрать время 👇"
)

# Пометка, что бот — демонстрационный (для портфолио)
DEMO_NOTE = "ℹ️ Это демо-бот для портфолио. Записи ненастоящие."


def services_text() -> str:
    lines = ["💈 <b>Услуги и цены</b>\n"]
    for svc in config.SERVICES.values():
        lines.append(
            f"{svc['title']} — <b>{svc['price']} ₽</b> · {svc['duration']} мин"
        )
    return "\n".join(lines)


def address_text() -> str:
    return (
        "📍 <b>Как нас найти</b>\n\n"
        f"{config.ADDRESS}\n"
        f"🕒 {config.WORKING_HOURS}\n"
        f"📞 {config.PHONE}\n\n"
        f'<a href="{config.MAP_URL}">Открыть на карте</a>'
    )


def _month_ru(m: int) -> str:
    months = [
        "января", "февраля", "марта", "апреля", "мая", "июня",
        "июля", "августа", "сентября", "октября", "ноября", "декабря",
    ]
    return months[m - 1]


def pretty_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {_month_ru(d.month)}"


def booking_summary(data: dict) -> str:
    svc = config.SERVICES[data["service_key"]]
    master = config.MASTERS[data["master_key"]]
    return (
        "📋 <b>Проверьте запись</b>\n\n"
        f"{svc['title']} — {svc['price']} ₽\n"
        f"💈 Мастер: {master}\n"
        f"📅 Дата: {pretty_date(data['date'])}\n"
        f"🕐 Время: {data['time']}\n"
        f"👤 Имя: {data['name']}\n\n"
        "Всё верно?"
    )


def booking_confirmed(data: dict, booking_id: int) -> str:
    svc = config.SERVICES[data["service_key"]]
    master = config.MASTERS[data["master_key"]]
    return (
        "✅ <b>Вы записаны!</b>\n\n"
        f"{svc['title']}\n"
        f"💈 Мастер: {master}\n"
        f"📅 {pretty_date(data['date'])} в {data['time']}\n"
        f"📍 {config.ADDRESS}\n\n"
        f"🔔 Напомним за {config.REMINDER_MINUTES_BEFORE} мин до визита.\n"
        f"№ записи: {booking_id}"
    )
