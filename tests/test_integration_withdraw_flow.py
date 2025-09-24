# tests/test_integration_withdraw_flow.py
import pytest
import asyncio
from unittest.mock import AsyncMock, patch
from features.rewards.rewards import RewardsManager
from features.commands.withdraw import Withdraw

VALID_WALLET = "0x1234567890abcdef1234567890abcdef12345678"

@pytest.fixture
def setup_flow():
    """Set up Withdraw cog with isolated RewardsManager."""
    rm = RewardsManager(file_path=None)
    rm.reset_rewards()
    cog = Withdraw(rewards_mgr=rm)
    return cog, rm

@pytest.mark.asyncio
async def test_full_event_to_withdraw_flow_with_failures(setup_flow):
    """Simulate a reward event, user accrues tokens, then withdraws successfully and handles failures."""
    cog, rm = setup_flow
    user_id = "9999"

    # Step 1: Event triggers reward accrual
    rm.add_reward(user_id, 75)
    assert rm.get_reward(user_id) == 75

    # Step 2: Mock Discord context for withdraw command
    mock_ctx = AsyncMock()
    mock_ctx.author.id = user_id
    mock_ctx.send = AsyncMock()

    # --- Successful withdrawal ---
    with patch("features.commands.withdraw.send_tokens", new=AsyncMock(return_value="0xFAKETXHASH")):
        success = await cog._withdraw_logic(user_id, 50, VALID_WALLET, send_fn=mock_ctx.send)

    assert success is True
    assert rm.get_reward(user_id) == 25
    last_msg = mock_ctx.send.call_args.args[0]
    assert "Withdrawal of 50.0000 🪜SCAF" in last_msg
    assert "New balance: 25.0000" in last_msg

    # --- Attempt withdrawal exceeding balance (insufficient funds) ---
    fail_result_insufficient = await cog._withdraw_logic(user_id, 30, VALID_WALLET, send_fn=mock_ctx.send)

    assert fail_result_insufficient is False
    # Balance should remain unchanged
    assert rm.get_reward(user_id) == 25
    last_msg = mock_ctx.send.call_args.args[0]
    assert "Insufficient balance" in last_msg
    assert "requested 30.0000" in last_msg

    # --- Attempt withdrawal that fails due to blockchain error ---
    with patch("features.commands.withdraw.send_tokens", new=AsyncMock(side_effect=Exception("network error"))):
        fail_result_blockchain = await cog._withdraw_logic(user_id, 10, VALID_WALLET, send_fn=mock_ctx.send)

    assert fail_result_blockchain is False
    # Balance should be refunded
    assert rm.get_reward(user_id) == 25
    last_msg = mock_ctx.send.call_args.args[0]
    assert "Withdrawal failed" in last_msg
    assert "Amount refunded" in last_msg
-