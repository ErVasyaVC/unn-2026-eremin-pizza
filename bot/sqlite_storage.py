import sqlite3
from contextlib import closing
from pathlib import Path

from .order import Order


class SQLiteStorage:
    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path)) as connection, connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS orders (
                    user_id INTEGER PRIMARY KEY, pizza TEXT, size TEXT
                )"""
            )

    def get(self, user_id: int) -> Order | None:
        with closing(sqlite3.connect(self.path)) as connection:
            row = connection.execute(
                "SELECT pizza, size FROM orders WHERE user_id = ?", (user_id,)
            ).fetchone()
        return Order(row[0], row[1]) if row is not None else None

    def save(self, user_id: int, order: Order) -> None:
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute(
                """INSERT INTO orders (user_id, pizza, size) VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET pizza = excluded.pizza,
                size = excluded.size""",
                (user_id, order.pizza, order.size),
            )

    def delete(self, user_id: int) -> None:
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("DELETE FROM orders WHERE user_id = ?", (user_id,))
