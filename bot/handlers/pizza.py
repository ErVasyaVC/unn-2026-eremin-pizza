from ..catalog import PIZZAS, SIZES
from ..messenger import Callback, Messenger, Update
from ..order import Order, OrderStorage


class PizzaHandler:
    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    def can_handle(self, update: Update) -> bool:
        return isinstance(update.event, Callback) and update.event.data in PIZZAS

    def handle(self, update: Update) -> None:
        event = update.event
        assert isinstance(event, Callback)
        order = self.storage.get(event.user_id)
        if order is not None and order.pizza is None:
            self.messenger.delete_message(event.chat_id, event.message_id)
            self.messenger.send_message(event.chat_id, "Выберите размер", SIZES)
            self.storage.save(event.user_id, Order(pizza=event.data))
        self.messenger.answer_callback(event.id)
