import os
import tempfile

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import FSInputFile, Message

from database import Database


def get_router(db: Database) -> Router:
    router = Router()

    @router.message(Command("add"))
    async def cmd_add(message: Message) -> None:
        # Команда /add должна содержать текст после команды
        parts = (message.text or "").split(maxsplit=1)
        if len(parts) < 2:
            await message.answer("Использование: /add Купить молоко")
            return

        task_text = parts[1].strip()
        user_name = (
            message.from_user.username
            or message.from_user.full_name
            or str(message.from_user.id)
        )

        db.add_task(task_text, user_name)
        await message.answer("Задача добавлена ✅")

    @router.message(Command("list"))
    async def cmd_list(message: Message) -> None:
        tasks = db.list_tasks()
        if not tasks:
            await message.answer("Список задач пуст.")
            return

        # Формируем простой список
        lines = []
        for task_id, text, user, created_at in tasks:
            lines.append(f"{task_id}. {text} — {user} ({created_at})")

        await message.answer("\n".join(lines))

    @router.message(Command("list_csv"))
    async def cmd_list_csv(message: Message) -> None:
        # Экспортируем задачи в временный CSV-файл и отправляем
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        temp_file.close()

        try:
            db.export_csv(temp_file.name)
            await message.answer_document(
                FSInputFile(temp_file.name),
                caption="Список задач в CSV",
            )
        finally:
            if os.path.exists(temp_file.name):
                os.remove(temp_file.name)

    return router
