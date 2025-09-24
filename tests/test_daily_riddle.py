# tests/test_daily_riddle.py
import asyncio
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from features.daily_riddle.loader import DailyRiddle
from discord import TextChannel

# -----------------------------
# Fixtures
# -----------------------------

@pytest.fixture
def event_loop():
    """Create a fresh event loop for each test (Python 3.12 safe)."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop
    loop.close()


@pytest.fixture
def mock_bot(event_loop):
    """Mock Discord bot_test object with proper event loop."""
    bot = MagicMock()
    bot.loop = event_loop
    return bot


@pytest.fixture
def daily_riddle(mock_bot):
    """Return DailyRiddle instance with a patched riddles list."""
    dr = DailyRiddle(mock_bot)
    dr.riddles_list = [
        {"riddle": "I speak without a mouth", "acceptable_answers": ["echo"]}
    ]
    return dr


@pytest.fixture
def mock_channel():
    """Mock a Discord TextChannel."""
    channel = AsyncMock(spec=TextChannel)
    channel.name = "daily-riddle🔮"
    channel.send = AsyncMock(return_value=AsyncMock())
    channel.purge = AsyncMock()
    return channel


@pytest.fixture
def mock_message(mock_channel):
    """Mock a Discord message from a user."""
    message = AsyncMock()
    message.channel = mock_channel
    message.author.bot = False
    message.content = "echo"
    message.delete = AsyncMock()
    message.author.mention = "@testuser"
    return message


# -----------------------------
# Tests
# -----------------------------

@pytest.mark.asyncio
async def test_post_microquest(daily_riddle, mock_channel):
    with patch("features.daily_riddle.loader.some_api_call", new_callable=AsyncMock):
        msg = await daily_riddle.post_microquest(mock_channel)
        # Assert channel.send was called
        mock_channel.send.assert_called()
        # Assert riddle message object returned
        assert msg is not None
        # Ensure active riddle and correct answer are set
        assert daily_riddle.active_riddle is not None
        assert daily_riddle.correct_answer == "echo"


@pytest.mark.asyncio
async def test_check_guess_correct(daily_riddle, mock_message):
    with patch("features.daily_riddle.loader.rewards_manager.add_reward") as mock_reward, \
            patch.object(daily_riddle, "post_microquest", new_callable=AsyncMock) as mock_post:
        # Set up current active riddle and answer
        daily_riddle.active_riddle = {"riddle": "I speak without a mouth", "acceptable_answers": ["echo"]}
        daily_riddle.correct_answer = "echo"
        daily_riddle.riddle_base_reward = 0.5

        await daily_riddle.check_guess(mock_message)

        # Reward should be given
        mock_reward.assert_called_once_with(str(mock_message.author.id), 0.5)
        # Channel should be locked
        assert daily_riddle.channel_locked is True
        # Ensure post_microquest is called to post next riddle
        mock_post.assert_called_once()


@pytest.mark.asyncio
async def test_check_guess_incorrect(daily_riddle, mock_message):
    with patch("features.daily_riddle.loader.rewards_manager.add_reward") as mock_reward:
        daily_riddle.active_riddle = {"riddle": "I speak without a mouth", "acceptable_answers": ["echo"]}
        daily_riddle.correct_answer = "echo"

        # Send wrong guess
        mock_message.content = "wrongguess"
        await daily_riddle.check_guess(mock_message)

        # No reward should be given
        mock_reward.assert_not_called()
        # Incorrect guess should be tracked
        assert "wrongguess" in daily_riddle.incorrect_guesses


@pytest.mark.asyncio
async def test_clear_channel(daily_riddle, mock_channel):
    # Add a mix of pinned and non-pinned messages
    msg1 = AsyncMock()
    msg1.pinned = False
    msg2 = AsyncMock()
    msg2.pinned = True
    mock_channel.purge = AsyncMock()

    await daily_riddle.clear_channel(mock_channel)
    mock_channel.purge.assert_called()
