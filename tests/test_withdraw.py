import pytest
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock
from features.commands.withdraw import Withdraw

import tempfile

# ------------------------------
# Fixture: temporary rewards file
# ------------------------------
@pytest.fixture
def setup_rewards() -> Path:
    """
    Create a temporary player_rewards.json file for testing.
    Ensures proper cleanup on Windows.
    """
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
    tmp_path = Path(tmp_file.name)
    tmp_file.close()  # <-- release file handle for Windows

    # Initial mock data: user 123 has 500 🪜SCAF
    initial_data = {"123": 500}
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(initial_data, f)

    print(f"[DEBUG][Test] Created temporary rewards file at {tmp_path}")
    yield tmp_path

    # Cleanup
    if tmp_path.exists():
        tmp_path.unlink(missing_ok=True)
        print(f"[DEBUG][Test] Deleted temporary rewards file at {tmp_path}")


# ------------------------------
# Helper: patch send_tokens
# ------------------------------
def patch_send_tokens(monkeypatch):
    async def mock_send_tokens(wallet_address: str, amount: int):
        print(f"[MOCK][Test] send_tokens called with {wallet_address}, {amount}")

    # Patch the actual send_tokens function
    monkeypatch.setattr("features.commands.withdraw.send_tokens", mock_send_tokens)
    print("[DEBUG][Test] Patched send_tokens with mock")


# ------------------------------
# Test: successful withdrawal
# ------------------------------
@pytest.mark.asyncio
async def test_successful_withdraw(monkeypatch, setup_rewards):
    patch_send_tokens(monkeypatch)

    mock_ctx = MagicMock()
    mock_ctx.author.id = 123
    mock_ctx.send = AsyncMock()

    # Instantiate the cog with the temporary rewards file
    cog = Withdraw(MagicMock(), rewards_file=setup_rewards)

    await cog.withdraw(mock_ctx, 200, "0xWalletAddress")  # withdraw 200

    # Check user balance updated
    with setup_rewards.open("r", encoding="utf-8") as f:
        rewards = json.load(f)
    assert rewards["123"] == 300

    # Check that ctx.send was called
    mock_ctx.send.assert_awaited_with("Withdrawal of 200 🪜SCAF to 0xWalletAddress successful!")


# ------------------------------
# Test: insufficient balance
# ------------------------------
@pytest.mark.asyncio
async def test_insufficient_balance(monkeypatch, setup_rewards):
    patch_send_tokens(monkeypatch)

    mock_ctx = MagicMock()
    mock_ctx.author.id = 123
    mock_ctx.send = AsyncMock()

    cog = Withdraw(MagicMock(), rewards_file=setup_rewards)

    await cog.withdraw(mock_ctx, 600, "0xWalletAddress")  # withdraw more than balance

    # Ensure balance did not change
    with setup_rewards.open("r", encoding="utf-8") as f:
        rewards = json.load(f)
    assert rewards["123"] == 500

    # Check that ctx.send was called with insufficient balance message
    mock_ctx.send.assert_awaited_with(
        "Insufficient balance: You have 500 🪜SCAF, requested 600"
    )
