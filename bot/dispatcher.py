from collections.abc import Sequence
from typing import Protocol

from .messenger import Update


class Handler(Protocol):
    def can_handle(self, update: Update) -> bool: ...

    async def handle(self, update: Update) -> None: ...


class Dispatcher:
    def __init__(self, handlers: Sequence[Handler]) -> None:
        self.handlers = tuple(handlers)

    async def dispatch(self, update: Update) -> None:
        for handler in self.handlers:
            if handler.can_handle(update):
                await handler.handle(update)
                return
