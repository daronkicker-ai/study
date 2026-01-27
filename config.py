import os

from dotenv import load_dotenv


# Загружаем переменные окружения из .env рядом с этим файлом
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")


def load_env() -> None:
    """
    Загружаем .env с учетом частых кодировок Windows.
    """
    if not os.path.exists(ENV_PATH):
        return

    for encoding in ("utf-8-sig", "utf-16", "cp1251", "utf-8"):
        try:
            with open(ENV_PATH, "r", encoding=encoding) as env_file:
                load_dotenv(stream=env_file, override=True)
            return
        except UnicodeError:
            continue


load_env()


# Токен Telegram-бота
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Путь к файлу базы данных SQLite
DB_PATH = os.getenv("DB_PATH", "tasks.db")
# Если путь относительный — делаем его относительно проекта
if not os.path.isabs(DB_PATH):
    DB_PATH = os.path.join(BASE_DIR, DB_PATH)

if not BOT_TOKEN:
    raise ValueError("Не найден BOT_TOKEN в .env")
