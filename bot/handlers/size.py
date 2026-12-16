from ..catalog import DRINKS, SIZES
from ..messenger import Callback, Messenger, Update
from ..order import Order, OrderStorage
from .callback_response import respond_to_callback


class SizeHandler:
    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    def can_handle(self, update: Update) -> bool:
        return isinstance(update.event, Callback) and update.event.data in SIZES

    async def handle(self, update: Update) -> None:
        event = update.event
        assert isinstance(event, Callback)
        order = self.storage.get(event.user_id)
        if order is not None and order.pizza is not None and order.size is None:
            await respond_to_callback(self.messenger, event, "Выберите напиток", DRINKS)
            self.storage.save(event.user_id, Order(pizza=order.pizza, size=event.data))
            return
        await self.messenger.answer_callback(event.id)
