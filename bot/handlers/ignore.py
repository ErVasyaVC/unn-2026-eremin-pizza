from ..messenger import Update


class IgnoreHandler:
    def can_handle(self, update: Update) -> bool:
        return True

    def handle(self, update: Update) -> None:
        pass
