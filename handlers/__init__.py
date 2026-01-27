from typing import List

from aiogram import Router

from database import Database
from .start import get_router as get_start_router
from .tasks import get_router as get_tasks_router


def setup_routers(db: Database) -> List[Router]:
    # Собираем и возвращаем все роутеры
    return [
        get_start_router(),
        get_tasks_router(db),
    ]
