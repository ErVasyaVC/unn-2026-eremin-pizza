import os
from pathlib import Path
from urllib.parse import urlsplit


def load_settings() -> tuple[str, str, Path]:
    settings = {}
    env_file = Path(".env")
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                key, separator, value = line.partition("=")
                if separator:
                    settings[key.strip()] = value.strip()

    token = os.environ.get("TELEGRAM_TOKEN", settings.get("TELEGRAM_TOKEN", "")).strip()
    base_url = os.environ.get(
        "TELEGRAM_BASE_URL",
        settings.get("TELEGRAM_BASE_URL", "https://api.telegram.org"),
    ).strip()
    if not token:
        raise ValueError("Задайте TELEGRAM_TOKEN")
    url = urlsplit(base_url)
    if url.scheme not in {"http", "https"} or not url.hostname:
        raise ValueError("Задайте корректный TELEGRAM_BASE_URL")
    database = os.environ.get(
        "PIZZA_DB_PATH", settings.get("PIZZA_DB_PATH", "data/orders.sqlite3")
    )
    return base_url, token, Path(database)
