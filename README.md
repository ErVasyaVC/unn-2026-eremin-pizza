# Асинхронный Telegram-бот заказа пиццы

Бот принимает команду `/start` и предлагает выбрать пиццу, размер и напиток. В итоге показывает выбранные позиции теми же словами, что были на кнопках. Повторный `/start` сбрасывает выбор пользователя. Незавершённые заказы хранятся в SQLite по идентификатору пользователя.

## Запуск

Нужен Python 3.12+. Скопируйте `.env.example` командой `make env`, заполните `TELEGRAM_TOKEN` токеном от BotFather и запустите `make run` из корня проекта. Переменные окружения имеют приоритет над `.env`.

- `TELEGRAM_BASE_URL` по умолчанию равен `https://api.telegram.org`.
- `PIZZA_DB_PATH` по умолчанию равен `data/orders.sqlite3`.

## Docker

```bash
make build
docker run --rm --env-file .env -v pizza-orders:/app/data telegram-pizza-bot-async
```

Именованный том сохраняет SQLite при пересоздании контейнера. Для опубликованного образа подставьте `ghcr.io/ervasyavc/unn-2026-eremin-pizza-async:latest` вместо `telegram-pizza-bot-async`.

## Архитектура и проверки

`LongPolling` обновляет offset для всей полученной пачки и продолжает опрос, пока `Dispatcher` обрабатывает события. У каждого пользователя очередь по `from.id`. На одном шаге заказа три запроса выполняются параллельно. Диспетчер ведёт заказ через интерфейс `OrderStorage`. Формат Telegram API обрабатывает адаптер `TelegramMessenger`, а доступ к SQLite сосредоточен в `sqlite_storage.py`.

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
make check
```

`make check` запускает Ruff, Mypy и тесты. GitHub Actions выполняет эти проверки и собирает контейнер для pull requests в `async`. При push в `async` публикует образ в GHCR.
