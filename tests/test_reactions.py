# tests/test_reactions.py
import unittest
from unittest.mock import MagicMock, AsyncMock, patch
from typing import Any

from features.microquests import loader  # adjust import if needed


class TestPrivateThreadsReactions(unittest.IsolatedAsyncioTestCase):
    """Unit tests for private thread handling and microquest refresh."""

    async def asyncSetUp(self) -> None:
        """Set up mock client, guild, channel, and messages for testing."""
        # --- Mock bot_test client ---
        self.mock_client = MagicMock()
        self.mock_client.user = MagicMock(id=999)

        # --- Mock the microquest board channel ---
        self.mock_channel = AsyncMock()
        self.mock_channel.name = loader.BOARD_CHANNEL_NAME

        # --- Mock message returned by send ---
        self.mock_message = AsyncMock()
        self.mock_message.create_thread = AsyncMock(return_value=AsyncMock(id=9999))
        self.mock_channel.send = AsyncMock(return_value=self.mock_message)

        # --- Mock guild containing the board channel ---
        self.mock_guild = MagicMock()
        self.mock_guild.text_channels = [self.mock_channel]
        self.mock_client.guilds = [self.mock_guild]

        # --- Patch discord.utils.get to find channel by name ---
        patcher = patch(
            "discord.utils.get",
            side_effect=lambda seq, name: next(
                (c for c in seq if getattr(c, "name", None) == name), None
            )
        )
        patcher.start()
        self.addCleanup(patcher.stop)

        # --- Setup dummy microquest data ---
        loader.data.MICROQUEST_TEMPLATES.clear()
        loader.data.MICROQUEST_TEMPLATES.append({
            "id": 1,
            "title": "Test Quest",
            "task": "Do something",
            "emoji": "🗡️"
        })

        # Reset microquest message reference
        loader.current_mq_message_ref[0] = None

        # Apply mocks to loader hooks for private threads
        self.mock_client.mock_channel = self.mock_channel
        self.mock_client.mock_message = self.mock_message

    async def test_auto_refresh_creates_new_thread(self) -> None:
        """
        Test that refresh_microquest posts a message to the board channel.

        Checks:
        - The board message is sent exactly once.
        - The message reference is stored in current_mq_message_ref.
        """
        await loader.refresh_microquest(self.mock_client)

        # Verify the board channel send was awaited
        self.mock_channel.send.assert_awaited_once()

        # Verify current_mq_message_ref is updated
        self.assertIs(loader.current_mq_message_ref[0], self.mock_message)

    async def test_bot_ignores_self_as_player(self) -> None:
        """
        Ensure the bot_test does not create a private thread for its own user ID.
        """
        payload = MagicMock()
        payload.user_id = self.mock_client.user.id

        await loader.handle_new_player(self.mock_client, payload)

        # create_thread should not be awaited because it's the bot_test itself
        self.mock_message.create_thread.assert_not_awaited()

    async def test_successive_private_threads(self) -> None:
        """
        Test that multiple players can successfully create private threads.

        Steps:
        - Iterate over several fake player IDs.
        - Call handle_new_player for each.
        - Ensure create_thread was awaited once per player.
        """
        players = [1001, 1002, 1003]

        for user_id in players:
            payload: Any = MagicMock()
            payload.user_id = user_id
            await loader.handle_new_player(self.mock_client, payload)

        # create_thread should be awaited once per non-bot_test player
        self.assertEqual(self.mock_message.create_thread.await_count, len(players))


if __name__ == "__main__":
    unittest.main()
