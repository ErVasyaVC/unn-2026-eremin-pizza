import asyncio
import logging
from collections import deque

from .dispatcher import Dispatcher
from .messenger import Messenger, Update


class LongPolling:
    def __init__(self, messenger: Messenger, dispatcher: Dispatcher) -> None:
        self.messenger = messenger
        self.dispatcher = dispatcher
        self.offset = 0
        self._queues: dict[int, deque[Update]] = {}
        self._workers: set[asyncio.Task[None]] = set()

    async def poll_once(self) -> None:
        updates = await self.messenger.get_updates(self.offset)
        for update in updates:
            self.offset = max(self.offset, update.id + 1)
            if update.event is None:
                continue
            user_id = update.event.user_id
            if user_id in self._queues:
                self._queues[user_id].append(update)
            else:
                queue = deque([update])
                self._queues[user_id] = queue
                task = asyncio.create_task(self._process(user_id, queue))
                self._workers.add(task)
                task.add_done_callback(self._workers.discard)

    async def _process(self, user_id: int, queue: deque[Update]) -> None:
        try:
            while queue:
                update = queue.popleft()
                try:
                    await self.dispatcher.dispatch(update)
                except Exception:
                    logging.exception("Ошибка обработки обновления %s", update.id)
        finally:
            del self._queues[user_id]

    async def close(self) -> None:
        if self._workers:
            await asyncio.gather(*self._workers)
