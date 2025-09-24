# --- conftest.py ---
import sys
from pathlib import Path
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from datetime import datetime, timedelta

# tests/conftest.py
import pytest
from features.rewards.rewards import rewards_manager

@pytest.fixture(autouse=True)
def reset_rewards():
    """
    Automatically clears rewards_manager before each test.
    Autouse=True applies it to all tests in the session.
    """
    rewards_manager.reset_rewards()
# ------------------------------
# Patch sys.path to include project root
# ------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Imports after sys.path patch
from bot import bot
from features.microquests import data
from features.rewards.rewards import RewardsManager
from features.commands.withdraw import Withdraw

# ------------------------------
# Fixture: Patch RewardsManager to use in-memory store
# ------------------------------
@pytest.fixture(autouse=True)
def patch_rewards_file(monkeypatch):
    """Avoid file I/O in tests by using in-memory rewards dict."""
    monkeypatch.setattr(
        RewardsManager,
        "_load_rewards",
        lambda self: setattr(self, "_rewards", {})
    )
    monkeypatch.setattr(
        RewardsManager,
        "_save_rewards",
        lambda self: None
    )

# ------------------------------
# Fixture: Patch send_tokens to fake blockchain transfer
# ------------------------------
@pytest.fixture(autouse=True)
def patch_send_tokens(monkeypatch):
    async def fake_send_tokens(wallet_address, amount):
        return "FAKE_TX_HASH"
    monkeypatch.setattr("features.commands.withdraw.send_tokens", fake_send_tokens)

# ------------------------------
# Fixture: Setup bot for testing
# ------------------------------
@pytest.fixture(autouse=True)
def setup_test_bot(monkeypatch):
    """Mocks bot.user, bot.get_channel, and registers Withdraw cog."""
    # Patch bot.user as a read-only property
    fake_user = MagicMock()
    fake_user.id = 1234
    monkeypatch.setattr(type(bot), "user", property(lambda self: fake_user))

    # Patch bot.get_channel to return AsyncMock.send
    def fake_get_channel(channel_id):
        ch = MagicMock()
        ch.send = AsyncMock()
        return ch
    monkeypatch.setattr(bot, "get_channel", fake_get_channel)

    # Register Withdraw cog
    withdraw_cog = Withdraw(bot=bot, rewards_mgr=RewardsManager(file_path=None))
    bot.add_cog(withdraw_cog)

    # Ensure balance command is registered
    try:
        from features.rewards.commands import setup_balance_command
        setup_balance_command(bot)
    except ModuleNotFoundError:
        pass  # If module missing, skip (fix in test code)

    yield

    # Cleanup: remove Withdraw cog after each test
    bot.remove_cog(withdraw_cog.qualified_name)

# ------------------------------
# Fixture: Mock bot environment for microquests
# ------------------------------
@pytest.fixture
def mock_bot_env(monkeypatch):
    """Provides guild, hidden channel, member, thread, and message mocks."""
    mock_member = MagicMock()
    mock_member.id = 1234
    mock_member.display_name = "Tester"
    mock_member.mention = "@tester"

    mock_guild = MagicMock()

    # Hidden channel and message
    mock_hidden_channel = MagicMock()
    mock_msg = AsyncMock()
    mock_msg.create_thread = AsyncMock()
    mock_hidden_channel.send = AsyncMock(return_value=mock_msg)

    # Thread
    mock_thread = MagicMock()
    mock_thread.send = AsyncMock()
    mock_thread.add_user = AsyncMock()

    # Patch bot.get_channel to always return the hidden channel
    monkeypatch.setattr(bot, "get_channel", lambda channel_id: mock_hidden_channel)

    return {
        "guild": mock_guild,
        "hidden_channel": mock_hidden_channel,
        "member": mock_member,
        "thread": mock_thread,
        "msg": mock_msg,
    }

# ------------------------------
# Fixture: RewardsManager for direct tests
# ------------------------------
@pytest.fixture
def rewards_mgr():
    return RewardsManager(file_path=None)

# ------------------------------
# Fixture: Mock Discord context
# ------------------------------
@pytest.fixture
def mock_ctx():
    ctx = MagicMock()
    ctx.author = MagicMock()
    ctx.author.id = 1234
    ctx.author.mention = "@tester"
    ctx.send = AsyncMock()
    return ctx

# ------------------------------
# Fixture: Withdraw cog (independent of real bot)
# ------------------------------
@pytest.fixture
def withdraw_cog(rewards_mgr):
    bot_mock = MagicMock()
    return Withdraw(bot=bot_mock, rewards_mgr=rewards_mgr)

# ------------------------------
# Fixture: Fake time for cooldown tests
# ------------------------------
class FakeNow:
    def __init__(self):
        self._now = datetime.utcnow()

    def advance(self, **kwargs):
        self._now += timedelta(**kwargs)

    def utcnow(self):
        return self._now

@pytest.fixture
def fake_now(monkeypatch):
    fn = FakeNow()
    monkeypatch.setattr("features.commands.withdraw.datetime", fn)
    return fn

# ------------------------------
# Fixture: Reset microquest globals before/after tests
# ------------------------------
@pytest.fixture(autouse=True)
def reset_microquest_globals():
    yield
    data.CURRENT_MICROQUEST = None
    data.ACTIVE_ATTEMPTS.clear()
    data.THREAD_ATTEMPTS.clear()

# ------------------------------
# Fixture: Mock bot and message for private thread tests
# ------------------------------
@pytest.fixture
def mock_message():
    """Async mock message with create_thread and edit."""
    msg = MagicMock()
    msg.id = 42
    msg.create_thread = AsyncMock()
    msg.edit = AsyncMock()
    return msg

@pytest.fixture
def mock_bot(mock_message):
    """Mock bot with user, guilds, and a channel returning mock_message."""
    bot = MagicMock()
    bot.user = MagicMock()
    bot.user.id = 9999
    bot.guilds = []

    # Provide a channel attribute that returns mock_message when send is called
    bot.mock_channel = MagicMock()
    bot.mock_channel.send = AsyncMock(return_value=mock_message)

    # Attach message for private thread tests
    bot.mock_message = mock_message
    return bot
