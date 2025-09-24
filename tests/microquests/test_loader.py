# tests/microquests/test_loader.py
import unittest
from unittest.mock import AsyncMock, MagicMock

from features.microquests import loader


class TestLoader(unittest.IsolatedAsyncioTestCase):
    """
    Test the loader module's microquest posting functions.
    Uses IsolatedAsyncioTestCase for async support.
    """

    async def asyncSetUp(self):
        # Fake bot_test setup
        self.bot = MagicMock()

        # Fake channel with async send and create_thread
        self.fake_channel = AsyncMock()
        self.fake_channel.send = AsyncMock()
        self.fake_channel.create_thread = AsyncMock()

        # Ensure post_microquest uses this channel
        self.bot.mock_channel = self.fake_channel

    async def test_post_microquest_sends_message(self):
        """
        Ensure post_microquest sends a message to the bot_test's mock_channel.
        """
        # Call the async function
        await loader.post_microquest(self.bot, "Test Quest")

        # Verify send was awaited
        self.fake_channel.send.assert_awaited_once()

        # Verify message content
        args, kwargs = self.fake_channel.send.call_args
        self.assertIn("Microquest posted", args[0])


if __name__ == "__main__":
    unittest.main()
