import asyncio
import logging

from aiogram import Bot, Dispatcher

from config import BOT_TOKEN, DB_PATH
from database.db import Database
from handlers import setup_routers


async def main() -> None:
    # Включаем базовое логирование, чтобы видеть ошибки
    logging.basicConfig(level=logging.INFO)

    # Создаем бота и диспетчер
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Инициализируем базу данных и создаем таблицы
    db = Database(DB_PATH)
    db.create_tables()

    # Подключаем роутеры
    for router in setup_routers(db):
        dp.include_router(router)

    # Запускаем поллинг
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
