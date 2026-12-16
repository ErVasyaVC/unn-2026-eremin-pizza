from ..messenger import Update


class IgnoreHandler:
    def can_handle(self, update: Update) -> bool:
        return True

    async def handle(self, update: Update) -> None:
        pass
