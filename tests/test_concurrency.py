import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase
from unittest.mock import Mock, call

from bot.__main__ import build_dispatcher
from bot.long_polling import LongPolling
from bot.messenger import Callback, Message, Messenger, Update
from bot.order import Order
from bot.sqlite_storage import SQLiteStorage


class ConcurrencyTests(IsolatedAsyncioTestCase):
    async def test_poll_and_user_queues_while_requests_are_pending(self) -> None:
        folder = self.enterContext(TemporaryDirectory())
        storage = SQLiteStorage(Path(folder) / "orders.sqlite3")
        storage.save(1, Order())
        messenger = Mock(spec=Messenger)
        polling = LongPolling(messenger, build_dispatcher(messenger, storage))
        sent: asyncio.Queue[str] = asyncio.Queue()
        release_first = asyncio.Event()
        release_poll = asyncio.Event()
        release_other = asyncio.Event()

        async def get_updates(offset: int) -> list[Update]:
            if offset == 0:
                return [
                    Update(1, Callback("pizza", 1, 10, 11, "margherita")),
                    Update(2, Callback("size", 1, 10, 12, "small")),
                    Update(3, Message(20, 2, "/start")),
                    Update(4, Message(30, 3, "/start")),
                ]
            sent.put_nowait(f"poll:{offset}")
            await release_poll.wait()
            return []

        async def delete(chat_id: int, message_id: int) -> None:
            sent.put_nowait(f"delete:{message_id}")
            if message_id == 11:
                await release_first.wait()

        async def answer(callback_id: str) -> None:
            sent.put_nowait(f"answer:{callback_id}")
            if callback_id == "pizza":
                await release_first.wait()

        async def send(
            chat_id: int, text: str, menu: dict[str, str] | None = None
        ) -> None:
            sent.put_nowait(f"send:{chat_id}:{text}")
            if chat_id in (20, 30):
                await release_other.wait()
            elif text == "Выберите размер":
                await release_first.wait()

        messenger.get_updates.side_effect = get_updates
        messenger.delete_message.side_effect = delete
        messenger.answer_callback.side_effect = answer
        messenger.send_message.side_effect = send

        await polling.poll_once()
        next_poll = asyncio.create_task(polling.poll_once())
        try:
            async with asyncio.timeout(2):
                first = [await sent.get() for _ in range(6)]
                self.assertCountEqual(
                    first,
                    [
                        "poll:5",
                        "delete:11",
                        "answer:pizza",
                        "send:10:Выберите размер",
                        "send:20:Выберите пиццу",
                        "send:30:Выберите пиццу",
                    ],
                )
                self.assertTrue(sent.empty())
                self.assertFalse(next_poll.done())
                self.assertEqual(
                    messenger.get_updates.await_args_list, [call(0), call(5)]
                )
                release_first.set()
                second = [await sent.get() for _ in range(3)]
                self.assertCountEqual(
                    second, ["delete:12", "answer:size", "send:10:Выберите напиток"]
                )
        finally:
            release_first.set()
            release_other.set()
            release_poll.set()
            await next_poll
            await polling.close()

        await polling.poll_once()
        self.assertEqual(
            messenger.get_updates.await_args_list, [call(0), call(5), call(5)]
        )
        self.assertEqual(storage.get(1), Order("margherita", "small"))
