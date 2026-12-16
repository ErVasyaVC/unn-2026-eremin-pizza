from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Message:
    chat_id: int
    user_id: int
    text: str


@dataclass(frozen=True)
class Callback:
    id: str
    user_id: int
    chat_id: int
    message_id: int
    data: str


@dataclass(frozen=True)
class Update:
    id: int
    event: Message | Callback | None


class Messenger(Protocol):
    async def get_updates(self, offset: int) -> list[Update]: ...

    async def send_message(
        self, chat_id: int, text: str, options: dict[str, str] | None = None
    ) -> None: ...

    async def delete_message(self, chat_id: int, message_id: int) -> None: ...

    async def answer_callback(self, callback_id: str) -> None: ...
