import csv
import sqlite3
from datetime import datetime
from typing import List, Tuple


class Database:
    """
    Простой класс-обертка над SQLite3.
    Отвечает за создание таблиц и работу с задачами.
    """

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        # Открываем соединение к базе
        return sqlite3.connect(self.db_path)

    def create_tables(self) -> None:
        # Создаем таблицу задач, если ее еще нет
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    user TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            conn.commit()

    def add_task(self, text: str, user: str) -> None:
        # Сохраняем задачу в базу
        created_at = datetime.now().isoformat(sep=" ", timespec="seconds")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
                (text, user, created_at),
            )
            conn.commit()

    def list_tasks(self) -> List[Tuple[int, str, str, str]]:
        # Возвращаем все задачи из базы
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT id, text, user, created_at FROM tasks ORDER BY id ASC"
            )
            return cursor.fetchall()

    def export_csv(self, file_path: str) -> None:
        # Экспортируем задачи в CSV-файл
        tasks = self.list_tasks()
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "text", "user", "created_at"])
            writer.writerows(tasks)
