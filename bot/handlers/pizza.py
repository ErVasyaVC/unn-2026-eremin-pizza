from ..catalog import PIZZAS, SIZES
from ..messenger import Callback, Messenger, Update
from ..order import Order, OrderStorage
from .callback_response import respond_to_callback


class PizzaHandler:
    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    def can_handle(self, update: Update) -> bool:
        return isinstance(update.event, Callback) and update.event.data in PIZZAS

    async def handle(self, update: Update) -> None:
        event = update.event
        assert isinstance(event, Callback)
        order = self.storage.get(event.user_id)
        if order is not None and order.pizza is None:
            await respond_to_callback(self.messenger, event, "Выберите размер", SIZES)
            self.storage.save(event.user_id, Order(pizza=event.data))
            return
        await self.messenger.answer_callback(event.id)
