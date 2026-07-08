"""Меню, справочная информация, «Мои записи»."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import config
import db
import keyboards as kb
import texts
from callbacks import Menu, MyBooking

router = Router()


async def show_main_menu(message: Message) -> None:
    await message.answer(texts.WELCOME, reply_markup=kb.main_menu())


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await show_main_menu(message)


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "Я помогу записаться в барбершоп.\n\n"
        "/start — главное меню\n"
        "/book — быстрая запись\n\n"
        f"{texts.DEMO_NOTE}"
    )


@router.callback_query(Menu.filter(F.action == "home"))
async def cb_home(query: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await query.message.edit_text(texts.WELCOME, reply_markup=kb.main_menu())
    await query.answer()


@router.callback_query(Menu.filter(F.action == "services"))
async def cb_services(query: CallbackQuery) -> None:
    await query.message.edit_text(
        texts.services_text(), reply_markup=kb.back_home_kb()
    )
    await query.answer()


@router.callback_query(Menu.filter(F.action == "address"))
async def cb_address(query: CallbackQuery) -> None:
    await query.message.edit_text(
        texts.address_text(),
        reply_markup=kb.back_home_kb(),
        disable_web_page_preview=True,
    )
    await query.answer()


@router.callback_query(Menu.filter(F.action == "my_bookings"))
async def cb_my_bookings(query: CallbackQuery) -> None:
    bookings = await db.get_user_bookings(query.from_user.id)
    if not bookings:
        await query.message.edit_text(
            "У вас пока нет активных записей.\n\nНажмите «✂️ Записаться», чтобы выбрать время.",
            reply_markup=kb.back_home_kb(),
        )
        await query.answer()
        return

    lines = ["📅 <b>Ваши записи</b>\n"]
    for b in bookings:
        svc = config.SERVICES.get(b["service_key"], {}).get("title", b["service_key"])
        master = config.MASTERS.get(b["master_key"], b["master_key"])
        lines.append(
            f"• {texts.pretty_date(b['date'])} в {b['time']} — {svc}, мастер {master}"
        )
    await query.message.edit_text(
        "\n".join(lines), reply_markup=kb.my_bookings_kb(bookings)
    )
    await query.answer()


@router.callback_query(MyBooking.filter(F.action == "cancel"))
async def cb_cancel_booking(query: CallbackQuery, callback_data: MyBooking) -> None:
    ok = await db.cancel_booking(callback_data.booking_id, query.from_user.id)
    await query.answer("Запись отменена" if ok else "Не удалось отменить", show_alert=ok)
    # Обновляем список
    await cb_my_bookings(query)


@router.callback_query(Menu.filter(F.action == "noop"))
async def cb_noop(query: CallbackQuery) -> None:
    await query.answer("Этот слот недоступен")
