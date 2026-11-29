from .dispatcher import Dispatcher
from .messenger import Messenger


class LongPolling:
    def __init__(self, messenger: Messenger, dispatcher: Dispatcher) -> None:
        self.messenger = messenger
        self.dispatcher = dispatcher
        self.offset = 0

    def poll_once(self) -> None:
        for update in self.messenger.get_updates(self.offset):
            self.dispatcher.dispatch(update)
            self.offset = max(self.offset, update.id + 1)
