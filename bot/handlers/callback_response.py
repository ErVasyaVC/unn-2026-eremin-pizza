import asyncio
import logging

from ..messenger import Callback, Messenger


async def respond_to_callback(
    messenger: Messenger, event: Callback, text: str, menu: dict[str, str] | None = None
) -> None:
    message = (
        messenger.send_message(event.chat_id, text)
        if menu is None
        else messenger.send_message(event.chat_id, text, menu)
    )
    deleted, sent, answered = await asyncio.gather(
        messenger.delete_message(event.chat_id, event.message_id),
        message,
        messenger.answer_callback(event.id),
        return_exceptions=True,
    )
    for result in (deleted, answered):
        if isinstance(result, BaseException):
            logging.warning("Ошибка ответа на кнопку %s: %s", event.id, result)
    if isinstance(sent, BaseException):
        raise sent
