from ..catalog import PIZZAS
from ..messenger import Message, Messenger, Update
from ..order import Order, OrderStorage


class StartHandler:
    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    def can_handle(self, update: Update) -> bool:
        return isinstance(update.event, Message) and update.event.text == "/start"

    async def handle(self, update: Update) -> None:
        event = update.event
        assert isinstance(event, Message)
        self.storage.save(event.user_id, Order())
        await self.messenger.send_message(event.chat_id, "Выберите пиццу", PIZZAS)
