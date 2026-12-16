import json
from io import BytesIO
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch
from urllib.parse import parse_qs

from bot.long_polling import LongPolling
from bot.messenger import Callback, Update
from bot.telegram import TelegramMessenger


class TelegramTests(IsolatedAsyncioTestCase):
    async def test_polling_wire_format_and_offset(self) -> None:
        messenger = TelegramMessenger("http://localhost:8080/api/", "test")
        dispatcher = AsyncMock()
        polling = LongPolling(messenger, dispatcher)
        first_response = {
            "ok": True,
            "result": [
                {
                    "update_id": 42,
                    "callback_query": {
                        "id": "press",
                        "from": {"id": 10},
                        "message": {"message_id": 20, "chat": {"id": 30}},
                        "data": "cola",
                    },
                }
            ],
        }

        with patch(
            "bot.telegram.urlopen",
            side_effect=[
                BytesIO(json.dumps(first_response).encode()),
                BytesIO(b'{"ok":true,"result":[]}'),
            ],
        ) as urlopen:
            await polling.poll_once()
            await polling.poll_once()
            await polling.close()

        dispatcher.dispatch.assert_called_once_with(
            Update(42, Callback("press", 10, 30, 20, "cola"))
        )
        self.assertEqual(urlopen.call_count, 2)
        for index, request_call in enumerate(urlopen.call_args_list):
            request = request_call.args[0]
            self.assertEqual(
                request.full_url, "http://localhost:8080/api/bottest/getUpdates"
            )
            params = parse_qs(request.data.decode())
            self.assertEqual(params["offset"], [["0"], ["43"]][index])
            self.assertEqual(params["limit"], ["100"])
            self.assertEqual(params["timeout"], ["30"])
            self.assertEqual(
                json.loads(params["allowed_updates"][0]), ["message", "callback_query"]
            )

    async def test_keyboard_serialization(self) -> None:
        messenger = TelegramMessenger("http://localhost", "test")
        with patch(
            "bot.telegram.urlopen", return_value=BytesIO(b'{"ok":true,"result":{}}')
        ) as request:
            await messenger.send_message(1, "Напиток", {"none": "Без напитка"})
        params = parse_qs(request.call_args.args[0].data.decode())
        self.assertEqual(params["chat_id"], ["1"])
        self.assertEqual(
            json.loads(params["reply_markup"][0]),
            {"inline_keyboard": [[{"text": "Без напитка", "callback_data": "none"}]]},
        )
