"""Роутеры обработчиков."""
from aiogram import Router

from . import booking, common


def setup_routers() -> Router:
    router = Router()
    router.include_router(common.router)
    router.include_router(booking.router)
    return router
