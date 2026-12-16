from ..messenger import Callback, Messenger, Update


class UnknownCallbackHandler:
    def __init__(self, messenger: Messenger) -> None:
        self.messenger = messenger

    def can_handle(self, update: Update) -> bool:
        return isinstance(update.event, Callback)

    async def handle(self, update: Update) -> None:
        assert isinstance(update.event, Callback)
        await self.messenger.answer_callback(update.event.id)
