"""Модуль для работы с SQLite-базой данных комментариев."""
import sqlite3
from typing import Optional


class DatabaseRepository:
    """Репозиторий для таблицы comments."""

    NAME_MAX_LEN = 256
    MESSAGE_MAX_LEN = 8096

    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        # check_same_thread=False — на случай использования из разных потоков в тестах
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id      INTEGER PRIMARY KEY,
                name    TEXT NOT NULL CHECK(length(name) <= 256),
                message TEXT NOT NULL CHECK(length(message) <= 8096)
            )
            """
        )
        self.conn.commit()

    # ---------- валидация ----------
    @staticmethod
    def _validate_id(comment_id: int) -> None:
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            raise TypeError("comment_id должен быть int")
        if comment_id <= 0:
            raise ValueError("comment_id должен быть положительным")

    @classmethod
    def _validate_name(cls, username: str) -> None:
        if not isinstance(username, str):
            raise TypeError("username должен быть str")
        if not username:
            raise ValueError("username не может быть пустым")
        if len(username) > cls.NAME_MAX_LEN:
            raise ValueError(f"username длиннее {cls.NAME_MAX_LEN} символов")

    @classmethod
    def _validate_message(cls, message: str) -> None:
        if not isinstance(message, str):
            raise TypeError("message должен быть str")
        if len(message) > cls.MESSAGE_MAX_LEN:
            raise ValueError(f"message длиннее {cls.MESSAGE_MAX_LEN} символов")

    # ---------- CRUD ----------
    def get_by_id(self, comment_id: int) -> Optional[dict]:
        """Возвращает запись по id или None."""
        self._validate_id(comment_id)
        row = self.conn.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,),
        ).fetchone()
        return dict(row) if row else None

    def get_by_name(self, username: str) -> list[dict]:
        """Возвращает список всех записей пользователя."""
        self._validate_name(username)
        rows = self.conn.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,),
        ).fetchall()
        return [dict(r) for r in rows]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        """Добавляет запись. Бросает sqlite3.IntegrityError при дубле id."""
        self._validate_id(comment_id)
        self._validate_name(username)
        self._validate_message(message)
        self.conn.execute(
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
            (comment_id, username, message),
        )
        self.conn.commit()
        return True

    def update(self, comment_id: int, new_message: str) -> bool:
        """Обновляет message по id. Возвращает False, если записи нет."""
        self._validate_id(comment_id)
        self._validate_message(new_message)
        cur = self.conn.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id),
        )
        self.conn.commit()
        return cur.rowcount > 0

    def delete(self, comment_id: int) -> bool:
        """Удаляет запись по id. Возвращает False, если записи нет."""
        self._validate_id(comment_id)
        cur = self.conn.execute(
            "DELETE FROM comments WHERE id = ?", (comment_id,)
        )
        self.conn.commit()
        return cur.rowcount > 0

    def clear_all(self) -> None:
        self.conn.execute("DELETE FROM comments")
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()