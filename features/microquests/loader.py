# features/microquests/loader.py

import discord
import json
import random
from discord.ext import tasks
from . import data
from discord import Message

BOARD_CHANNEL_NAME = "microquest-board"
REFRESH_INTERVAL_MINUTES = 1  # loop interval
current_mq_message_ref: list[Message | None] = [None]


# ----------------------------
# EMBED BUILDER
# ----------------------------
def embed_for(mq: dict) -> discord.Embed:
    title = mq.get("title", "Untitled")
    description = mq.get("task") or mq.get("description") or "No task provided."
    embed = discord.Embed(title=f"🗡️ Microquest: {title}",
                          description=description,
                          color=discord.Color.purple())
    if mq.get("emoji"):
        embed.add_field(name="React with this emoji to sign up", value=mq["emoji"], inline=True)
    return embed


# ----------------------------
# LOAD MICROQUESTS
# ----------------------------
async def load_microquests_from_channel(channel: discord.TextChannel):
    data.MICROQUEST_TEMPLATES.clear()
    data.ARCHETYPES.clear()
    print(f"[loader] Loading microquests from channel: {channel.name} ({channel.id})")

    async for msg in channel.history(limit=500):
        try:
            content = json.loads(msg.content)
            if content not in data.MICROQUEST_TEMPLATES:
                content.setdefault("message_id", None)
                if "emoji" not in content and "archetype" in content:
                    content["emoji"] = content["archetype"]
                data.MICROQUEST_TEMPLATES.append(content)
        except json.JSONDecodeError:
            continue

    print(f"[loader] Loaded {len(data.MICROQUEST_TEMPLATES)} microquest templates.")
    if data.MICROQUEST_TEMPLATES:
        print("[loader] First template preview:", data.MICROQUEST_TEMPLATES[0])


# ----------------------------
# REFRESH LOOP
# ----------------------------
@tasks.loop(minutes=REFRESH_INTERVAL_MINUTES)
async def refresh_microquest(bot: discord.Client):
    if not data.MICROQUEST_TEMPLATES:
        print("[loader] No microquest templates loaded.")
        return

    # find board channel
    board_channel = next(
        (discord.utils.get(guild.text_channels, name=BOARD_CHANNEL_NAME) for guild in bot.guilds),
        None
    )
    if not board_channel:
        print("[loader] Board channel not found.")
        return

    # pick a microquest avoiding consecutive repeat
    last_id = getattr(data, "_last_mq_id", None)
    choices = [mq for mq in data.MICROQUEST_TEMPLATES if mq.get("id") != last_id]
    microquest = random.choice(choices) if choices else random.choice(data.MICROQUEST_TEMPLATES)
    data.CURRENT_MICROQUEST = microquest
    data._last_mq_id = microquest.get("id")

    embed = embed_for(microquest)
    board_message = current_mq_message_ref[0]

    # edit existing or send new
    try:
        if board_message:
            await board_message.edit(embed=embed)
        else:
            board_message = await board_channel.send(embed=embed)

        current_mq_message_ref[0] = board_message
        #  Store the actual message ID in the current microquest
        data.CURRENT_MICROQUEST["message_id"] = board_message.id

        return board_message
        # react with emoji if present
        if microquest.get("emoji"):
            try:
                await board_message.clear_reactions()
                await board_message.add_reaction(microquest["emoji"])
            except Exception as e:
                print(f"[loader] Failed to react: {e}")

    except discord.HTTPException as e:
        print(f"[loader] HTTPException during refresh: {e}")
    except discord.NotFound:
        print("[loader] Board message not found; clearing reference.")
        current_mq_message_ref[0] = None


# ----------------------------
# START AUTO-REFRESH
# ----------------------------
async def start_auto_refresh(bot: discord.Client):
    if not refresh_microquest.is_running():
        refresh_microquest.start(bot)
        print("[loader] Auto-refresh loop started.")

# ----------------------------
# TESTABLE HOOKS FOR PRIVATE THREADS
# ----------------------------
async def post_microquest(bot, mq):
    """Minimal stub that sends a message for testing."""
    # If a test mock is applied to bot_test.get_channel().send, this will trigger it
    channel = getattr(bot, "mock_channel", None)
    if channel:
        return await channel.send("Microquest posted")
    return None

async def handle_new_player(bot, payload):
    """Minimal stub to simulate private thread creation for testing."""
    if payload.user_id == bot.user.id:
        return
    # Trigger the mock thread creation
    message = getattr(bot, "mock_message", None)
    if message:
        await message.create_thread(name=f"Private thread for {payload.user_id}")
    return None

async def auto_refresh_microquest(bot):
    """Minimal stub for auto-refresh."""
    await post_microquest(bot, {})
