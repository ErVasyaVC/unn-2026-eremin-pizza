import logging
from time import sleep

from .config import load_settings
from .dispatcher import Dispatcher
from .long_polling import LongPolling
from .sqlite_storage import SQLiteStorage
from .telegram import TelegramError, TelegramMessenger


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    try:
        base_url, token, database = load_settings()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from None

    messenger = TelegramMessenger(base_url, token)
    dispatcher = Dispatcher(messenger, SQLiteStorage(database))
    polling = LongPolling(messenger, dispatcher)
    logging.info("Бот заказа пиццы запущен")
    try:
        while True:
            try:
                polling.poll_once()
            except TelegramError as error:
                if not error.retryable:
                    raise SystemExit(str(error)) from None
                logging.warning("%s. Повтор через 5 секунд", error)
                sleep(5)
    except KeyboardInterrupt:
        logging.info("Бот заказа пиццы остановлен")


if __name__ == "__main__":
    main()
