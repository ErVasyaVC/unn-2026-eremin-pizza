from .messenger import Callback, Message, Messenger, Update
from .order import Order, OrderStorage

PIZZAS = {
    "margherita": "Маргарита",
    "pepperoni": "Пепперони",
    "four_cheese": "Четыре сыра",
    "hawaiian": "Гавайская",
    "napoletano": "Неаполитанская",
}
SIZES = {"small": "Маленькая", "medium": "Средняя", "large": "Большая"}
DRINKS = {
    "juice": "Сок",
    "mors": "Морс",
    "tea": "Чай",
    "cola": "Кола",
    "none": "Без напитка",
}


class Dispatcher:
    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    def dispatch(self, update: Update) -> None:
        event = update.event
        if isinstance(event, Message) and event.text == "/start":
            self.storage.save(event.user_id, Order())
            self.messenger.send_message(event.chat_id, "Выберите пиццу", PIZZAS)
        elif isinstance(event, Callback):
            self._callback(event)

    def _callback(self, callback: Callback) -> None:
        order = self.storage.get(callback.user_id)
        if order is not None:
            self._advance(callback, order)
        self.messenger.answer_callback(callback.id)

    def _advance(self, callback: Callback, order: Order) -> None:
        choice = callback.data
        chat_id = callback.chat_id
        if order.pizza is None and choice in PIZZAS:
            self.messenger.delete_message(chat_id, callback.message_id)
            self.messenger.send_message(chat_id, "Выберите размер", SIZES)
            self.storage.save(callback.user_id, Order(pizza=choice))
        elif order.pizza is not None and order.size is None and choice in SIZES:
            self.messenger.delete_message(chat_id, callback.message_id)
            self.messenger.send_message(chat_id, "Выберите напиток", DRINKS)
            self.storage.save(callback.user_id, Order(pizza=order.pizza, size=choice))
        elif order.pizza is not None and order.size is not None and choice in DRINKS:
            self.messenger.delete_message(chat_id, callback.message_id)
            self.messenger.send_message(
                chat_id,
                f"Ваш заказ\nПицца: {PIZZAS[order.pizza]}\n"
                f"Размер: {SIZES[order.size]}\nНапиток: {DRINKS[choice]}",
            )
            self.storage.delete(callback.user_id)
