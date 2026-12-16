from unittest import IsolatedAsyncioTestCase
from unittest.mock import Mock, call

from bot.dispatcher import Dispatcher, Handler
from bot.messenger import Update


class DispatcherTests(IsolatedAsyncioTestCase):
    async def test_only_first_matching_handler_runs(self) -> None:
        update = Update(1, None)
        first = Mock(spec=Handler)
        first.can_handle.return_value = False
        added = Mock(spec=Handler)
        added.can_handle.return_value = True
        fallback = Mock(spec=Handler)

        await Dispatcher([first, added, fallback]).dispatch(update)

        self.assertEqual(first.mock_calls, [call.can_handle(update)])
        self.assertEqual(
            added.mock_calls, [call.can_handle(update), call.handle(update)]
        )
        self.assertEqual(fallback.mock_calls, [])
