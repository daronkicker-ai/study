from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from keyboards import main_menu


def get_router() -> Router:
    router = Router()

    @router.message(CommandStart())
    async def cmd_start(message: Message) -> None:
        # Приветствие и подсказка по командам
        text = (
            "Привет! Я бот для командных задач.\n"
            "Команды:\n"
            "/add <задача> — добавить задачу\n"
            "/list — список задач\n"
            "/list_csv — скачать CSV-файл"
        )
        await message.answer(text, reply_markup=main_menu())

    return router
