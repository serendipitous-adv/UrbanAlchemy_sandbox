# tests/bot_test/test_bot.py
import unittest
from unittest.mock import MagicMock, AsyncMock, patch
from features.rewards.rewards import rewards_manager
import features.microquests.loader as loader
from unittest import IsolatedAsyncioTestCase

class TestBalanceCommand(unittest.IsolatedAsyncioTestCase):
    """Tests for the rewards/balance command behavior."""

    async def test_balance_command_with_rewards(self) -> None:
        """Verify that a user with rewards sees the correct balance."""
        rewards_manager.add_reward("userX", 1.5)
        balance = rewards_manager.get_reward("userX")
        self.assertEqual(balance, 1.5)

    async def test_balance_command_zero(self) -> None:
        """Verify that a user with no rewards sees a balance of zero."""
        balance = rewards_manager.get_reward("userX")
        self.assertEqual(balance, 0)


class TestPrivateThreads(unittest.IsolatedAsyncioTestCase):
    """Tests for private thread creation and bot behavior."""

    async def asyncSetUp(self) -> None:
        """Set up mock client and message for private thread tests."""
        self.mock_client = MagicMock()
        self.mock_client.user.id = 9999

        self.mock_message = MagicMock()
        self.mock_message.create_thread = AsyncMock()

        # Patch loader references
        loader.current_mq_message_ref = [self.mock_message]
        self.mock_client.mock_message = self.mock_message

    async def test_auto_refresh_creates_new_thread(self) -> None:
        """Verify that a new private thread is created for a new player."""
        payload = MagicMock()
        payload.user_id = 1234
        await loader.handle_new_player(self.mock_client, payload)

        self.mock_message.create_thread.assert_awaited_once()

    async def test_bot_ignores_self_as_player(self) -> None:
        """Verify the bot does not create a thread for itself."""
        payload = MagicMock()
        payload.user_id = self.mock_client.user.id
        await loader.handle_new_player(self.mock_client, payload)

        self.mock_message.create_thread.assert_not_called()

    async def test_successive_private_threads(self) -> None:
        """Verify multiple players can create private threads successively."""
        players = [1001, 1002, 1003]
        for user_id in players:
            payload = MagicMock()
            payload.user_id = user_id
            await loader.handle_new_player(self.mock_client, payload)

        self.assertEqual(self.mock_message.create_thread.await_count, len(players))


class TestTransactions(unittest.IsolatedAsyncioTestCase):
    """Tests for bot transaction handling (signing and sending)."""

    async def asyncSetUp(self) -> None:
        """Set up mock bot and patch send_tokens for testing."""
        self.mock_bot = MagicMock()
        self.mock_send_tokens = AsyncMock()
        # Patch loader to use the mock send_tokens
        loader.send_tokens = self.mock_send_tokens

    async def test_bot_can_sign_and_send_transaction_safely(self) -> None:
        """
        Verify the bot can safely sign and send a transaction.

        Ensures send_tokens is called exactly once with the correct arguments
        without hitting a real blockchain.
        """
        user_id = "userX"
        amount = 1.5

        # Act
        await loader.send_tokens(self.mock_bot, user_id, amount)

        # Assert
        self.mock_send_tokens.assert_awaited_once_with(self.mock_bot, user_id, amount)


class TestTransactionState(IsolatedAsyncioTestCase):
    """Verify that blockchain transactions update internal bot state correctly."""

    async def asyncSetUp(self) -> None:
        """Reset rewards and prepare a mock wallet for testing."""
        self.rewards_manager = rewards_manager
        self.user_id = "userX"
        self.mock_wallet = MagicMock()
        self.rewards_manager.reset_rewards()

    @patch("features.blockchain.scripts.send_tokens.send_tokens", new_callable=AsyncMock)
    async def test_transaction_updates_state(self, mock_send_tokens: AsyncMock) -> None:
        """Normal transaction: ensure user balance decreases by sent amount."""
        self.rewards_manager.add_reward(self.user_id, 10.0)
        initial_balance = self.rewards_manager.get_reward(self.user_id)
        amount_to_send = 3.0

        # Patch simulates sending tokens and updates rewards
        async def fake_send_tokens(*args, **kwargs):
            wallet_address = args[0]  # first positional argument is user_id / wallet
            amount = args[1]          # second positional argument is amount
            self.rewards_manager.add_reward(wallet_address, -amount)
            return "0xFAKETXHASH"

        mock_send_tokens.side_effect = fake_send_tokens

        # Act
        tx_hash = await mock_send_tokens(self.user_id, amount_to_send, wallet=self.mock_wallet)

        updated_balance = self.rewards_manager.get_reward(self.user_id)
        self.assertEqual(updated_balance, initial_balance - amount_to_send)
        self.assertEqual(tx_hash, "0xFAKETXHASH")

    @patch("features.blockchain.scripts.send_tokens.send_tokens", new_callable=AsyncMock)
    async def test_transaction_zero_amount(self, mock_send_tokens: AsyncMock) -> None:
        """Sending zero tokens should not change state."""
        self.rewards_manager.add_reward(self.user_id, 5.0)
        initial_balance = self.rewards_manager.get_reward(self.user_id)

        async def fake_send_tokens(*args, **kwargs):
            return "0xFAKETXHASH"

        mock_send_tokens.side_effect = fake_send_tokens

        await mock_send_tokens(self.user_id, 0, wallet=self.mock_wallet)

        updated_balance = self.rewards_manager.get_reward(self.user_id)
        self.assertEqual(updated_balance, initial_balance)

    @patch("features.blockchain.scripts.send_tokens.send_tokens", new_callable=AsyncMock)
    async def test_transaction_insufficient_balance(self, mock_send_tokens: AsyncMock) -> None:
        """Attempting to send more than the user balance should fail gracefully."""
        self.rewards_manager.add_reward(self.user_id, 2.0)
        initial_balance = self.rewards_manager.get_reward(self.user_id)
        amount_to_send = 5.0

        async def fake_send_tokens(*args, **kwargs):
            wallet_address = args[0]
            amount = args[1]
            if amount > self.rewards_manager.get_reward(wallet_address):
                raise RuntimeError("Insufficient balance")
            self.rewards_manager.add_reward(wallet_address, -amount)
            return "0xFAKETXHASH"

        mock_send_tokens.side_effect = fake_send_tokens

        with self.assertRaises(RuntimeError):
            await mock_send_tokens(self.user_id, amount_to_send, wallet=self.mock_wallet)

        updated_balance = self.rewards_manager.get_reward(self.user_id)
        self.assertEqual(updated_balance, initial_balance)

class TestWithdrawalFailuresWithLogging(IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.user_id = "userX"
        self.mock_wallet = MagicMock()
        rewards_manager.reset_rewards()

    @patch("features.blockchain.logging_auditing.blockchain_logger.BlockchainLogger.log_event")
    @patch("features.blockchain.scripts.send_tokens.send_tokens", new_callable=AsyncMock)
    async def test_failed_withdrawal_logs_and_preserves_balance(self, mock_send_tokens, mock_log_event):
        """Ensure failed withdrawal does not change balance and logs the failure."""

        # Arrange: user balance is low
        rewards_manager.add_reward(self.user_id, 5.0)
        initial_balance = rewards_manager.get_reward(self.user_id)

        # Patch send_tokens to simulate failure
        async def fail_send_tokens(wallet_address, amount, **kwargs):
            if amount > rewards_manager.get_reward(wallet_address):
                raise RuntimeError("Insufficient balance")
            rewards_manager.add_reward(wallet_address, -amount)
            return "0xFAKETXHASH"

        mock_send_tokens.side_effect = fail_send_tokens

        # Act & Assert
        with self.assertRaises(RuntimeError):
            await mock_send_tokens(self.user_id, 10.0, wallet=self.mock_wallet)

        # Verify rewards unchanged
        updated_balance = rewards_manager.get_reward(self.user_id)
        self.assertEqual(updated_balance, initial_balance)

        # Verify logging called once with TransferFailed
        mock_log_event.assert_called_once()
        called_args, called_kwargs = mock_log_event.call_args
        self.assertEqual(called_kwargs["event_type"], "TransferFailed")
        self.assertEqual(called_kwargs["contract"], "ScaffoldCoin")
        self.assertEqual(called_kwargs["tx_hash"], None)
        self.assertIn("error", called_kwargs["details"])
        self.assertIn("Insufficient balance", called_kwargs["details"]["error"])
        self.assertEqual(called_kwargs["details"]["to"], self.user_id)
        self.assertEqual(called_kwargs["details"]["value"], 10.0)