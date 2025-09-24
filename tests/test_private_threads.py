import pytest
from unittest.mock import MagicMock, AsyncMock
from features.microquests import loader, data
from features.microquests.loader import current_mq_message_ref

@pytest.mark.asyncio
async def test_auto_refresh_creates_new_thread():
    from features.microquests import loader, data

    # Arrange: mock bot, guild, and board channel
    mock_message = AsyncMock()
    mock_message.id = 42
    mock_message.edit = AsyncMock()  # make edit awaitable

    mock_channel = AsyncMock()
    mock_channel.name = loader.BOARD_CHANNEL_NAME
    mock_channel.send = AsyncMock(return_value=mock_message)

    mock_guild = MagicMock()
    mock_guild.text_channels = [mock_channel]

    mock_bot = MagicMock()
    mock_bot.guilds = [mock_guild]
    mock_bot.user.id = 9999

    # Provide at least one microquest template
    data.MICROQUEST_TEMPLATES.clear()
    data.MICROQUEST_TEMPLATES.append({"id": 1, "title": "Test MQ"})

    # Provide a container for current message ref
    loader.current_mq_message_ref = [None]  # inject list container

    # Act
    msg = await loader.refresh_microquest(mock_bot)

    # Assert
    assert msg is mock_message
    assert loader.current_mq_message_ref[0] == mock_message



@pytest.mark.asyncio
async def test_bot_ignores_self_as_player():
    """
    Ensure the bot does not create a private thread for its own user ID.
    """
    mock_bot = MagicMock()
    mock_bot.user.id = 9999

    payload = MagicMock()
    payload.user_id = 9999  # same as bot

    # Act
    result = await loader.handle_new_player(mock_bot, payload)

    # Assert
    assert result is None


@pytest.mark.asyncio
async def test_successive_private_threads():
    """
    Test that multiple players can create private threads successfully.
    """
    mock_message = AsyncMock()
    mock_message.create_thread = AsyncMock()
    mock_message.id = 100

    mock_bot = MagicMock()
    mock_bot.user.id = 9999
    mock_bot.mock_message = mock_message

    # Simulate first player
    payload1 = MagicMock()
    payload1.user_id = 1
    await loader.handle_new_player(mock_bot, payload1)
    mock_message.create_thread.assert_called_with(name="Private thread for 1")

    # Simulate second player
    payload2 = MagicMock()
    payload2.user_id = 2
    await loader.handle_new_player(mock_bot, payload2)
    mock_message.create_thread.assert_called_with(name="Private thread for 2")
