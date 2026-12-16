import asyncio
import logging

from .config import load_settings
from .dispatcher import Dispatcher
from .handlers.drink import DrinkHandler
from .handlers.ignore import IgnoreHandler
from .handlers.pizza import PizzaHandler
from .handlers.size import SizeHandler
from .handlers.start import StartHandler
from .handlers.unknown_callback import UnknownCallbackHandler
from .long_polling import LongPolling
from .messenger import Messenger
from .order import OrderStorage
from .sqlite_storage import SQLiteStorage
from .telegram import TelegramError, TelegramMessenger


def build_dispatcher(messenger: Messenger, storage: OrderStorage) -> Dispatcher:
    return Dispatcher(
        [
            StartHandler(messenger, storage),
            PizzaHandler(messenger, storage),
            SizeHandler(messenger, storage),
            DrinkHandler(messenger, storage),
            UnknownCallbackHandler(messenger),
            IgnoreHandler(),
        ]
    )


async def run() -> None:
    logging.basicConfig(level=logging.INFO)
    try:
        base_url, token, database = load_settings()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from None

    messenger = TelegramMessenger(base_url, token)
    dispatcher = build_dispatcher(messenger, SQLiteStorage(database))
    polling = LongPolling(messenger, dispatcher)
    logging.info("Бот заказа пиццы запущен")
    try:
        while True:
            try:
                await polling.poll_once()
            except TelegramError as error:
                if not error.retryable:
                    raise SystemExit(str(error)) from None
                logging.warning("%s. Повтор через 5 секунд", error)
                await asyncio.sleep(5)
    finally:
        await polling.close()


def main() -> None:
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        logging.info("Бот заказа пиццы остановлен")


if __name__ == "__main__":
    main()
