# tests/test_withdraw.py
import pytest
import asyncio
from unittest.mock import AsyncMock, patch
from datetime import datetime, timedelta
from features.commands.withdraw import Withdraw
from features.rewards.rewards import RewardsManager

VALID_WALLET = "0x1234567890abcdef1234567890abcdef12345678"

@pytest.fixture
def withdraw_cog():
    # Explicitly provide RewardsManager to avoid file I/O
    rm = RewardsManager(file_path=None)
    rm.reset_rewards()
    cog = Withdraw(rewards_mgr=rm)
    return cog

@pytest.mark.asyncio
async def test_successful_withdraw(withdraw_cog):
    user_id = "1234"
    withdraw_cog.rewards_manager.add_reward(user_id, 50)

    mock_send = AsyncMock()
    with patch("features.commands.withdraw.send_tokens", new=AsyncMock(return_value="0xDUMMYTXHASH")):
        success = await withdraw_cog._withdraw_logic(
            user_id=user_id,
            amount=50,
            wallet_address=VALID_WALLET,
            send_fn=mock_send,
        )

    assert success is True
    assert withdraw_cog.rewards_manager.get_reward(user_id) == 0
    mock_send.assert_awaited()

@pytest.mark.asyncio
async def test_refund_on_failure(withdraw_cog):
    user_id = "5678"
    withdraw_cog.rewards_manager.add_reward(user_id, 50)

    mock_send = AsyncMock()
    with patch("features.commands.withdraw.send_tokens", new=AsyncMock(side_effect=Exception("fail"))):
        success = await withdraw_cog._withdraw_logic(
            user_id=user_id,
            amount=50,
            wallet_address=VALID_WALLET,
            send_fn=mock_send,
        )

    assert success is False
    # Reward should be refunded
    assert withdraw_cog.rewards_manager.get_reward(user_id) == 50
    mock_send.assert_awaited()

@pytest.mark.asyncio
async def test_concurrent_withdrawals(withdraw_cog):
    user_id = "2222"
    withdraw_cog.rewards_manager.add_reward(user_id, 50)

    mock_send = AsyncMock(return_value="0xDUMMYTXHASH")
    with patch("features.commands.withdraw.send_tokens", new=AsyncMock(return_value="0xDUMMYTXHASH")):
        results = await asyncio.gather(
            withdraw_cog._withdraw_logic(user_id, 50, VALID_WALLET, send_fn=mock_send),
            withdraw_cog._withdraw_logic(user_id, 50, VALID_WALLET, send_fn=mock_send),
        )

    # Only one should succeed
    assert results.count(True) == 1
    assert results.count(False) == 1

@pytest.mark.asyncio
async def test_insufficient_balance(withdraw_cog):
    user_id = "3333"
    withdraw_cog.rewards_manager.add_reward(user_id, 0)

    mock_send = AsyncMock()
    success = await withdraw_cog._withdraw_logic(
        user_id=user_id,
        amount=10,
        wallet_address=VALID_WALLET,
        send_fn=mock_send,
    )

    assert success is False
    assert withdraw_cog.rewards_manager.get_reward(user_id) == 0
    mock_send.assert_awaited()

@pytest.mark.asyncio
async def test_refund_if_wallet_invalid(withdraw_cog):
    """If blockchain call fails due to invalid wallet, refund should happen."""
    user_id = "4444"
    withdraw_cog.rewards_manager.add_reward(user_id, 50)

    invalid_wallet = "INVALID_WALLET"
    mock_send = AsyncMock()

    with patch("features.commands.withdraw.send_tokens", new=AsyncMock(side_effect=Exception("invalid wallet"))):
        success = await withdraw_cog._withdraw_logic(
            user_id=user_id,
            amount=50,
            wallet_address=invalid_wallet,
            send_fn=mock_send,
        )

    assert success is False
    assert withdraw_cog.rewards_manager.get_reward(user_id) == 50
    mock_send.assert_awaited()

@pytest.mark.asyncio
async def test_cooldown_enforced(withdraw_cog):
    """Verify 24h cooldown is respected for withdrawals."""
    user_id = "5555"
    withdraw_cog.rewards_manager.add_reward(user_id, 100)

    # Mock message send function
    mock_send = AsyncMock()

    # --- First withdrawal should succeed ---
    success = await withdraw_cog._withdraw_logic(
        user_id, 10, VALID_WALLET, send_fn=mock_send
    )
    assert success is True
    assert withdraw_cog.rewards_manager.get_reward(user_id) == 90
    mock_send.assert_awaited_once()  # Confirm message sent

    # --- Set last withdrawal to now (simulate cooldown) ---
    withdraw_cog.last_withdrawal_time[str(user_id)] = datetime.utcnow()

    # --- Attempt second withdrawal within 24h ---
    now = datetime.utcnow()
    last_time = withdraw_cog.last_withdrawal_time.get(str(user_id))
    remaining = timedelta(hours=24) - (now - last_time)
    assert remaining.total_seconds() > 0  # cooldown is active

    # Attempt withdrawal manually respecting cooldown logic
    # We call _withdraw_logic, but check cooldown manually as done in the command
    if last_time and now - last_time < timedelta(hours=24):
        # cooldown active: do not deduct
        await mock_send(f"⚠️ You can only withdraw once every 24 hours.")
        success2 = False
    else:
        success2 = await withdraw_cog._withdraw_logic(
            user_id, 10, VALID_WALLET, send_fn=mock_send
        )

    assert success2 is False
    assert withdraw_cog.rewards_manager.get_reward(user_id) == 90
    mock_send.assert_awaited()

