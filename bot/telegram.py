import asyncio
import json
from typing import NotRequired, TypedDict, cast
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .messenger import Callback, Message, Update


class TelegramError(Exception):
    def __init__(self, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.retryable = retryable


class TelegramMessage(TypedDict):
    chat: dict[str, int]
    message_id: int
    text: NotRequired[str]


TelegramIncomingMessage = TypedDict(
    "TelegramIncomingMessage",
    {
        "chat": dict[str, int],
        "from": NotRequired[dict[str, int]],
        "text": NotRequired[str],
    },
)
TelegramCallback = TypedDict(
    "TelegramCallback",
    {
        "id": str,
        "from": dict[str, int],
        "message": NotRequired[TelegramMessage],
        "data": NotRequired[str],
    },
)


class TelegramUpdate(TypedDict):
    update_id: int
    message: NotRequired[TelegramIncomingMessage]
    callback_query: NotRequired[TelegramCallback]


class TelegramMessenger:
    def __init__(self, base_url: str, token: str) -> None:
        self._endpoint = f"{base_url.rstrip('/')}/bot{token}"

    def _request(self, method: str, **params: int | str) -> object:
        request = Request(
            f"{self._endpoint}/{method}", data=urlencode(params).encode(), method="POST"
        )
        try:
            with urlopen(request, timeout=40) as response:
                payload = json.load(response)
        except HTTPError as error:
            error.close()
            raise TelegramError(
                f"{method}: HTTP {error.code}",
                retryable=error.code == 429 or error.code >= 500,
            ) from None
        except (URLError, OSError, ValueError):
            raise TelegramError(f"{method}: ошибка запроса", retryable=True) from None
        if not payload["ok"]:
            code = payload.get("error_code", 0)
            raise TelegramError(
                f"{method}: ошибка API ({code})",
                retryable=code == 429 or code >= 500,
            )
        return payload["result"]

    async def get_updates(self, offset: int) -> list[Update]:
        updates = cast(
            list[TelegramUpdate],
            await asyncio.to_thread(
                self._request,
                "getUpdates",
                offset=offset,
                timeout=30,
                limit=100,
                allowed_updates='["message","callback_query"]',
            ),
        )
        return [Update(update["update_id"], self._event(update)) for update in updates]

    @staticmethod
    def _event(update: TelegramUpdate) -> Message | Callback | None:
        message = update.get("message")
        if message is not None and "text" in message and "from" in message:
            return Message(
                message["chat"]["id"], message["from"]["id"], message["text"]
            )
        callback = update.get("callback_query")
        if callback is not None and "message" in callback:
            pressed = callback["message"]
            return Callback(
                callback["id"],
                callback["from"]["id"],
                pressed["chat"]["id"],
                pressed["message_id"],
                callback.get("data", ""),
            )
        return None

    async def send_message(
        self, chat_id: int, text: str, options: dict[str, str] | None = None
    ) -> None:
        params: dict[str, int | str] = {"chat_id": chat_id, "text": text}
        if options is not None:
            params["reply_markup"] = json.dumps(
                {
                    "inline_keyboard": [
                        [{"text": label, "callback_data": code}]
                        for code, label in options.items()
                    ]
                },
                ensure_ascii=False,
            )
        await asyncio.to_thread(self._request, "sendMessage", **params)

    async def delete_message(self, chat_id: int, message_id: int) -> None:
        await asyncio.to_thread(
            self._request, "deleteMessage", chat_id=chat_id, message_id=message_id
        )

    async def answer_callback(self, callback_id: str) -> None:
        await asyncio.to_thread(
            self._request, "answerCallbackQuery", callback_query_id=callback_id
        )
