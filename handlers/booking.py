"""Сценарий записи (FSM)."""
from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import db
import keyboards as kb
import reminders
import texts
from callbacks import Confirm, Menu, SelectDate, SelectMaster, SelectService, SelectTime
from states import Booking

router = Router()


async def _start_booking(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(Booking.service)
    await message.answer(
        "Выберите услугу:", reply_markup=kb.services_kb()
    )


@router.message(Command("book"))
async def cmd_book(message: Message, state: FSMContext) -> None:
    await _start_booking(message, state)


@router.callback_query(Menu.filter(F.action == "book"))
async def cb_book(query: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(Booking.service)
    await query.message.edit_text("Выберите услугу:", reply_markup=kb.services_kb())
    await query.answer()


# --- Шаг 1: услуга ---------------------------------------------------------
@router.callback_query(Booking.service, SelectService.filter())
async def choose_service(
    query: CallbackQuery, callback_data: SelectService, state: FSMContext
) -> None:
    await state.update_data(service_key=callback_data.key)
    await state.set_state(Booking.master)
    await query.message.edit_text("Выберите мастера:", reply_markup=kb.masters_kb())
    await query.answer()


# --- Шаг 2: мастер ---------------------------------------------------------
@router.callback_query(Booking.master, SelectMaster.filter())
async def choose_master(
    query: CallbackQuery, callback_data: SelectMaster, state: FSMContext
) -> None:
    await state.update_data(master_key=callback_data.key)
    await state.set_state(Booking.date)
    await query.message.edit_text("Выберите день:", reply_markup=kb.dates_kb())
    await query.answer()


@router.callback_query(Menu.filter(F.action == "to_masters"))
async def back_to_masters(query: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Booking.master)
    await query.message.edit_text("Выберите мастера:", reply_markup=kb.masters_kb())
    await query.answer()


# --- Шаг 3: дата -----------------------------------------------------------
@router.callback_query(Booking.date, SelectDate.filter())
async def choose_date(
    query: CallbackQuery, callback_data: SelectDate, state: FSMContext
) -> None:
    await state.update_data(date=callback_data.value)
    data = await state.get_data()
    taken = await db.get_taken_slots(data["master_key"], callback_data.value)
    await state.set_state(Booking.time)
    await query.message.edit_text(
        f"Свободное время на {texts.pretty_date(callback_data.value)}:",
        reply_markup=kb.times_kb(callback_data.value, taken),
    )
    await query.answer()


@router.callback_query(Menu.filter(F.action == "to_dates"))
async def back_to_dates(query: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Booking.date)
    await query.message.edit_text("Выберите день:", reply_markup=kb.dates_kb())
    await query.answer()


# --- Шаг 4: время ----------------------------------------------------------
@router.callback_query(Booking.time, SelectTime.filter())
async def choose_time(
    query: CallbackQuery, callback_data: SelectTime, state: FSMContext
) -> None:
    # Защита от гонки: слот мог быть занят, пока пользователь думал
    data = await state.get_data()
    taken = await db.get_taken_slots(data["master_key"], data["date"])
    if callback_data.value in taken:
        await query.answer("Увы, слот только что заняли. Выберите другой.", show_alert=True)
        await query.message.edit_reply_markup(
            reply_markup=kb.times_kb(data["date"], taken)
        )
        return
    await state.update_data(time=callback_data.value)
    await state.set_state(Booking.name)
    await query.message.edit_text(
        "Как вас зовут? Напишите имя для записи 👇\n\n"
        "<i>(или отправьте /start, чтобы отменить)</i>"
    )
    await query.answer()


# --- Шаг 5: имя ------------------------------------------------------------
@router.message(Booking.name, F.text)
async def enter_name(message: Message, state: FSMContext) -> None:
    name = message.text.strip()[:60]
    if not name:
        await message.answer("Пожалуйста, напишите имя текстом.")
        return
    await state.update_data(name=name)
    await state.set_state(Booking.confirm)
    data = await state.get_data()
    await message.answer(texts.booking_summary(data), reply_markup=kb.confirm_kb())


# --- Шаг 6: подтверждение --------------------------------------------------
@router.callback_query(Booking.confirm, Confirm.filter(F.action == "yes"))
async def confirm_yes(query: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()

    # Финальная проверка занятости слота
    taken = await db.get_taken_slots(data["master_key"], data["date"])
    if data["time"] in taken:
        await state.set_state(Booking.time)
        await query.message.edit_text(
            f"Слот {data['time']} только что заняли 😔 Выберите другое время:",
            reply_markup=kb.times_kb(data["date"], taken),
        )
        await query.answer()
        return

    booking_id = await db.add_booking(
        user_id=query.from_user.id,
        username=query.from_user.username,
        name=data["name"],
        service_key=data["service_key"],
        master_key=data["master_key"],
        date=data["date"],
        time=data["time"],
    )
    reminders.schedule_reminder(bot, booking_id, data["date"], data["time"])
    await query.message.edit_text(
        texts.booking_confirmed(data, booking_id), reply_markup=kb.back_home_kb()
    )
    await state.clear()
    await query.answer("Готово! ✂️")


@router.callback_query(Booking.confirm, Confirm.filter(F.action == "no"))
async def confirm_no(query: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await query.message.edit_text(
        "Запись отменена. Возвращайтесь, когда будете готовы 👋",
        reply_markup=kb.back_home_kb(),
    )
    await query.answer()
