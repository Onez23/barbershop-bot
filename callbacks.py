"""CallbackData-фабрики для inline-кнопок."""
from __future__ import annotations

from aiogram.filters.callback_data import CallbackData


class Menu(CallbackData, prefix="menu"):
    action: str  # book | services | address | my_bookings | home


class SelectService(CallbackData, prefix="svc"):
    key: str


class SelectMaster(CallbackData, prefix="mst"):
    key: str


class SelectDate(CallbackData, prefix="date"):
    value: str  # YYYY-MM-DD


class SelectTime(CallbackData, prefix="time", sep="~"):
    value: str  # HH:MM (двоеточие конфликтует со стандартным разделителем)


class Confirm(CallbackData, prefix="cfm"):
    action: str  # yes | no


class MyBooking(CallbackData, prefix="mb"):
    action: str  # cancel
    booking_id: int
