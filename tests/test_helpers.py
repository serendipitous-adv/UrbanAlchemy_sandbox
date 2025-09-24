# tests/test_helpers.py
import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock
from functools import wraps
import discord
from discord.ext import commands

# ---------------------------
# Async test decorator (mainly for unittest, pytest-asyncio doesn't need this)
# ---------------------------
def async_test(f):
    """Decorator to run async test functions in unittest.TestCase"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        return asyncio.run(f(*args, **kwargs))
    return wrapper

# ---------------------------
# Event loop fixture for pytest-asyncio
# ---------------------------
@pytest.fixture(scope="session")
def event_loop():
    """Create a new event loop for tests."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop
    loop.close()

# ---------------------------
# Mock bot fixture
# ---------------------------
@pytest.fixture
def mock_bot(mock_channel):
    bot = MagicMock(spec=commands.Bot)

    # Async methods
    bot.get_channel = AsyncMock(return_value=mock_channel)
    bot.fetch_channel = AsyncMock(return_value=mock_channel)
    bot.wait_for = AsyncMock()

    # Attach mock channel directly
    bot.mock_channel = mock_channel

    return bot

# ---------------------------
# Mock channel fixture
# ---------------------------
@pytest.fixture
def mock_channel(mock_message):
    """A mock TextChannel with async send()."""
    channel = AsyncMock()
    channel.name = "test-channel"
    channel.send = AsyncMock(return_value=mock_message)
    return channel

# ---------------------------
# Mock message fixture
# ---------------------------
@pytest.fixture
def mock_message():
    """A mock Discord message with async helpers."""
    message = AsyncMock(spec=discord.Message)

    # Methods we await in loader
    message.create_thread = AsyncMock()
    message.reply = AsyncMock()

    # Nested channel behavior
    message.channel = AsyncMock()
    message.channel.create_thread = AsyncMock()

    return message

# ---------------------------
# Mock context fixture
# ---------------------------
@pytest.fixture
def mock_ctx(mock_bot, mock_message):
    ctx = MagicMock()
    ctx.bot = mock_bot
    ctx.send = AsyncMock()
    ctx.message = mock_message
    ctx.author = MagicMock(id=12345, display_name="Tester", mention="@Tester")
    return ctx

# ---------------------------
# Example rewards fixture
# ---------------------------
@pytest.fixture
def setup_rewards(tmp_path):
    rewards_file = tmp_path / "player_rewards.json"
    rewards_file.write_text('{}')  # empty JSON
    return str(rewards_file)

# ---------------------------
# Lightweight helper mocks
# ---------------------------
class MockUser:
    def __init__(self, name="Tester", id=12345):
        self.name = name
        self.id = id

class MockThread:
    def __init__(self, name="Test Thread"):
        self.name = name
        self.messages = []

    async def send(self, content):
        self.messages.append(content)
        print(f"[MockThread] Bot would send: {content}")

class MockCtx:
    def __init__(self):
        self.sent_messages = []

    async def send(self, content):
        self.sent_messages.append(content)
        print(f"[MockCtx] Bot would send: {content}")
