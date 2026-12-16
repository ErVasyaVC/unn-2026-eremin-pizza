from ..catalog import DRINKS, PIZZAS, SIZES
from ..messenger import Callback, Messenger, Update
from ..order import OrderStorage
from .callback_response import respond_to_callback


class DrinkHandler:
    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    def can_handle(self, update: Update) -> bool:
        return isinstance(update.event, Callback) and update.event.data in DRINKS

    async def handle(self, update: Update) -> None:
        event = update.event
        assert isinstance(event, Callback)
        order = self.storage.get(event.user_id)
        if order is not None and order.pizza is not None and order.size is not None:
            await respond_to_callback(
                self.messenger,
                event,
                f"Ваш заказ\nПицца: {PIZZAS[order.pizza]}\n"
                f"Размер: {SIZES[order.size]}\nНапиток: {DRINKS[event.data]}",
            )
            self.storage.delete(event.user_id)
            return
        await self.messenger.answer_callback(event.id)
