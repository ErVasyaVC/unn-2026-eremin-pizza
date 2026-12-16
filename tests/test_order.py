from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, call

from bot.__main__ import build_dispatcher
from bot.catalog import DRINKS, PIZZAS, SIZES
from bot.messenger import Callback, Message, Messenger, Update
from bot.order import Order
from bot.sqlite_storage import SQLiteStorage


class OrderTests(TestCase):
    def setUp(self) -> None:
        folder = self.enterContext(TemporaryDirectory())
        self.path = Path(folder) / "orders.sqlite3"
        self.storage = SQLiteStorage(self.path)
        self.messenger = Mock(spec=Messenger)
        self.dispatcher = build_dispatcher(self.messenger, self.storage)

    def start(self, user: int = 3, text: str = "/start") -> None:
        self.dispatcher.dispatch(Update(1, Message(10, user, text)))

    def press(self, code: str, user: int = 3) -> None:
        self.dispatcher.dispatch(Update(2, Callback("click", user, 20, 30, code)))

    def test_all_combinations(self) -> None:
        for pizza, size, drink in product(PIZZAS, SIZES, DRINKS):
            with self.subTest(pizza=pizza, size=size, drink=drink):
                self.start()
                self.messenger.send_message.assert_called_with(
                    10, "Выберите пиццу", PIZZAS
                )
                for code, text, menu in (
                    (pizza, "Выберите размер", SIZES),
                    (size, "Выберите напиток", DRINKS),
                    (
                        drink,
                        f"Ваш заказ\nПицца: {PIZZAS[pizza]}\n"
                        f"Размер: {SIZES[size]}\nНапиток: {DRINKS[drink]}",
                        None,
                    ),
                ):
                    self.messenger.reset_mock()
                    self.press(code)
                    outgoing = (
                        call.send_message(20, text)
                        if menu is None
                        else call.send_message(20, text, menu)
                    )
                    self.assertEqual(
                        self.messenger.mock_calls,
                        [
                            call.delete_message(20, 30),
                            outgoing,
                            call.answer_callback("click"),
                        ],
                    )
                self.assertIsNone(self.storage.get(3))

    def test_restart_and_user_isolation(self) -> None:
        self.start()
        self.press("margherita")
        self.start(4)
        self.press("pepperoni", 4)
        self.dispatcher = build_dispatcher(self.messenger, SQLiteStorage(self.path))
        self.press("small")
        self.assertEqual(self.storage.get(3), Order("margherita", "small"))
        self.assertEqual(self.storage.get(4), Order("pepperoni"))
        self.start()
        self.press("none")
        self.assertEqual(self.storage.get(3), Order())

    def test_unrelated_input(self) -> None:
        self.start(text="/start extra")
        self.press("unknown")
        self.assertEqual(self.messenger.mock_calls, [call.answer_callback("click")])
        self.assertIsNone(self.storage.get(3))
