from ..catalog import DRINKS, PIZZAS, SIZES
from ..messenger import Callback, Messenger, Update
from ..order import OrderStorage


class DrinkHandler:
    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    def can_handle(self, update: Update) -> bool:
        return isinstance(update.event, Callback) and update.event.data in DRINKS

    def handle(self, update: Update) -> None:
        event = update.event
        assert isinstance(event, Callback)
        order = self.storage.get(event.user_id)
        if order is not None and order.pizza is not None and order.size is not None:
            self.messenger.delete_message(event.chat_id, event.message_id)
            self.messenger.send_message(
                event.chat_id,
                f"Ваш заказ\nПицца: {PIZZAS[order.pizza]}\n"
                f"Размер: {SIZES[order.size]}\nНапиток: {DRINKS[event.data]}",
            )
            self.storage.delete(event.user_id)
        self.messenger.answer_callback(event.id)
