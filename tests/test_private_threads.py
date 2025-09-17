# tests/test_private_threads.py

import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import asyncio

from features.microquests import loader

class TestPrivateThreads(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        # Mock client and bot user
        self.mock_client = MagicMock()
        self.mock_client.user = MagicMock(id=999)

        # Mock channel and message
        self.mock_channel = AsyncMock()
        self.mock_channel.name = "microquest-board"

        self.mock_message = AsyncMock()
        self.mock_message.id = 12345
        self.mock_message.create_thread = AsyncMock(return_value=AsyncMock(id=9999))
        self.mock_message.edit = AsyncMock()
        self.mock_message.add_reaction = AsyncMock()
        self.mock_message.clear_reactions = AsyncMock()

        self.mock_channel.send = AsyncMock(return_value=self.mock_message)

        # Assign mocks to client so loader stubs pick them up
        self.mock_client.mock_channel = self.mock_channel
        self.mock_client.mock_message = self.mock_message

        # Mock guild to hold our channel
        mock_guild = MagicMock()
        mock_guild.text_channels = [self.mock_channel]
        self.mock_client.guilds = [mock_guild]

        # Patch discord.utils.get so refresh_microquest finds the board channel
        patcher = patch(
            "discord.utils.get",
            side_effect=lambda seq, name: next((c for c in seq if getattr(c, "name", None) == name), None)
        )
        self.addCleanup(patcher.stop)
        self.mock_get = patcher.start()

        # Microquest template for tests
        loader.data.MICROQUEST_TEMPLATES.clear()
        loader.data.MICROQUEST_TEMPLATES.append({
            "id": 1,
            "title": "Test Quest",
            "task": "Do something",
            "emoji": "🗡️"
        })

        # Reset current message reference
        loader.current_mq_message_ref[0] = None

    async def test_auto_refresh_creates_new_thread(self):
        await loader.refresh_microquest(self.mock_client)
        print("DEBUG: send awaited?", self.mock_channel.send.await_count)
        self.mock_channel.send.assert_awaited_once()
        self.assertEqual(loader.current_mq_message_ref[0], self.mock_message)

    async def test_bot_ignores_self_as_player(self):
        mock_payload = MagicMock()
        mock_payload.user_id = self.mock_client.user.id
        await loader.handle_new_player(self.mock_client, mock_payload)
        self.mock_message.create_thread.assert_not_awaited()

    async def test_successive_private_threads(self):
        players = [1001, 1002, 1003]
        for user_id in players:
            payload = MagicMock()
            payload.user_id = user_id
            await loader.handle_new_player(self.mock_client, payload)

        print("DEBUG: create_thread awaited?", self.mock_message.create_thread.await_count)
        self.assertEqual(self.mock_message.create_thread.await_count, len(players))


if __name__ == "__main__":
    unittest.main()
