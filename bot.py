""" UrbanAlchemy Discord Bot
----------------------------

Main entry point for the UrbanAlchemy bot_test.

Purpose:
- Manages Discord connections, intents, and event handling.
- Tracks microquest attempts and player rewards.
- Handles reaction-based thread creation for microquests.
- Supports submission (!submit) and balance (!balance) commands.

Notes:
- Rewards are persisted in 'data/player_rewards.json'.
- Microquests are loaded asynchronously from a designated database channel.
- Integrates with custom modules in features.microquests.
"""

import os
import json
import random
from datetime import datetime, timezone
import asyncio
from unittest.mock import MagicMock
import functools
import traceback
import logging

import discord
from discord.ext import commands
from dotenv import load_dotenv

from features.microquests import loader, data
from features.rewards import rewards_manager  # singleton
from features.commands.submit import Submit
from features.commands.withdraw import Withdraw
from features.daily_riddle.loader import  DailyRiddle
# ---------------------------
# Set Bot intents
# ---------------------------
intents = discord.Intents.all()
intents.message_content = True  # explicitly force it on

# ----------------------------
# Enable verbose logging
# ----------------------------
VERBOSE = True  # toggle detailed logging
logging.basicConfig(
    level=logging.DEBUG if VERBOSE else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("UrbanAlchemyBot")
# ----------------------------
# Enable Try/Except error catching
# ----------------------------
def safe_async(fn):
    """Wrap an async function in a try/except to catch errors safely."""
    @functools.wraps(fn)
    async def wrapper(*args, **kwargs):
        try:
            return await fn(*args, **kwargs)
        except Exception as e:
            print(f"[ERROR] Exception in {fn.__name__}: {e}")
            traceback.print_exc()
    return wrapper

# ----------------------------
# Custom Bot Class
# ----------------------------
class UrbanAlchemyBot(commands.Bot):
    async def setup_hook(self):
        await self.add_cog(Submit(self))
        logger.info(" Submit Cog added")
        await self.add_cog(Withdraw(self))
        logger.info(" Withdraw Cog added")
        await self.add_cog(DailyRiddle(self))
        logger.info(" DailyRiddle Cog added")

# ----------------------------
# Intents and bot_test instantiation
# ----------------------------
intents = discord.Intents.all()
intents.message_content = True
bot = UrbanAlchemyBot(command_prefix="!", intents=intents)

# ----------------------------
# Environment & constants
# ----------------------------
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN not found in .env")

LOG_CHANNEL_NAME = "log"

# ----------------------------
# On message
# ----------------------------
@bot.event
@safe_async
async def on_message(message):
    try:
        # Ignore messages from bots (including itself)
        if message.author.bot:
            return

        # Debug: print every message the bot_test sees
        logger.debug(
            f"[on_message] Author: {message.author}, "
            f"Channel: {getattr(message.channel, 'name', message.channel)}, "
            f"Content: {message.content}"
        )

        # Keep commands working
        await bot.process_commands(message)

    except Exception as e:
        logger.error("Error in on_message: %s", e, exc_info=True)



# ----------------------------
# Helper function
# ----------------------------
def get_channel_by_name(guild, name):
    return discord.utils.get(guild.text_channels, name=name)

print("rewards_manager:", rewards_manager)
print("has add_reward:", hasattr(rewards_manager, "add_reward"))

# ----------------------------
# On ready: load microquests & post daily riddle
# ----------------------------
@bot.event
@safe_async
async def on_ready():
    try:
        logger.info(f"Logged in as {bot.user} (ID: {bot.user.id})")

        # Daily riddle posting
        daily_riddle_cog = bot.get_cog("DailyRiddle")
        for guild in bot.guilds:
            channel = discord.utils.get(guild.text_channels, name="daily-riddle🔮")
            if channel and daily_riddle_cog:
                await daily_riddle_cog.post_daily_riddle(channel)

        # Setup microquests
        async def setup_microquests():
            try:
                mq = data.CURRENT_MICROQUEST
                if not mq:
                    logger.warning("No current microquest loaded")
                else:
                    logger.info(f"Current microquest: {mq['title']}")

                for guild in bot.guilds:
                    db_channel = get_channel_by_name(guild, "microquest-database")
                    if db_channel:
                        await loader.load_microquests_from_channel(db_channel)
                    else:
                        logger.warning(f"microquest-database not found in guild {guild.name}")

                await loader.start_auto_refresh(bot)
            except Exception as e:
                logger.error("Error in setup_microquests: %s", e, exc_info=True)

        # Schedule microquests setup
        bot.loop.create_task(setup_microquests())

    except Exception as e:
        logger.error("Error in on_ready: %s", e, exc_info=True)


# ----------------------------
# Reactions: create threads
# ----------------------------
@bot.event
@safe_async
async def on_raw_reaction_add(payload):
    try:
        logger.debug(f"[on_raw_reaction_add] user={payload.user_id}, message={payload.message_id}, emoji={payload.emoji}")

        # Ignore reactions from the bot_test itself
        if payload.user_id == bot.user.id:
            return

        guild = bot.get_guild(payload.guild_id)
        if not guild:
            logger.warning("Guild not found for payload: %s", payload)
            return

        board_channel = guild.get_channel(payload.channel_id)
        if not board_channel:
            logger.warning("Board channel not found: %s", payload)
            return

        mq = data.CURRENT_MICROQUEST
        if not mq:
            logger.warning("No current microquest loaded")
            return

        if payload.message_id != mq.get("message_id"):
            logger.debug(f"Reaction not on current microquest message: {payload.message_id} != {mq.get('message_id')}")
            return

        if str(payload.emoji) != str(mq.get("emoji")):
            logger.debug(f"Reaction emoji mismatch: {payload.emoji} != {mq.get('emoji')}")
            return

        member = guild.get_member(payload.user_id)
        if not member:
            logger.debug(f"Member not found in guild: {payload.user_id}")
            return

        hidden_channel_name = "microquest-threads"
        hidden_channel = discord.utils.get(guild.text_channels, name=hidden_channel_name)
        if not hidden_channel:
            logger.debug(f"Hidden thread channel '{hidden_channel_name}' not found; aborting thread creation")
            return

        dummy_msg = await hidden_channel.send("‎")  # invisible character
        logger.debug(f"Dummy message sent: {dummy_msg.id}")

        thread_name = f"{mq['title']} — {member.display_name}"
        thread = await dummy_msg.create_thread(name=thread_name, auto_archive_duration=1440)
        logger.debug(f"Thread created: {thread.name} ({thread.id})")
        await dummy_msg.delete()
        logger.debug(f"Dummy message deleted: {dummy_msg.id}")

        try:
            await thread.add_user(member)
            logger.debug(f"Added {member.display_name} to thread {thread.name}")
        except Exception as e:
            logger.error(f"Failed to add {member.display_name} to thread: {e}", exc_info=True)

        thread_id = thread.id
        player_id = member.id
        quest_id = mq["id"]
        reward = mq.get("reward", 0)

        data.THREAD_ATTEMPTS[thread_id] = {
            "quest_id": quest_id,
            "player_id": player_id,
            "timestamp": datetime.now(timezone.utc),
            "reward": reward
        }
        logger.debug(f"THREAD_ATTEMPTS updated for thread {thread_id}")

        data.ACTIVE_ATTEMPTS.setdefault(quest_id, set()).add(player_id)
        logger.debug(f"ACTIVE_ATTEMPTS updated for quest {quest_id}: {data.ACTIVE_ATTEMPTS[quest_id]}")

        WELCOME_TEMPLATES = [
            "🌀 Welcome, adventurer! **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nBefore submitting with !submit, share any notes, photos, or observations you collected during the quest.",
            "🌿 Greetings! Quest: **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nTip: Include reflections, screenshots, or short logs here in the thread before using !submit to record your completion.",
            "⚔️ Step into the quest: **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nSuggested: write what you did, what you noticed, or attach images. Then finish by typing !submit.",
            "🌙 Path awaits: **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nUse this thread to document your process — text, files, or even emojis — before submitting with !submit.",
            "✨ Personal quest: **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nShare any discoveries or outputs here, then complete the quest with `!submit` to earn your reward."
        ]

        reward_val = mq.get("reward", 0)
        welcome_msg = random.choice(WELCOME_TEMPLATES).format(
            title=mq['title'],
            description=mq.get('description', ''),
            reward=reward_val
        )
        await thread.send(f"👋 Welcome {member.mention}! {welcome_msg}")
        logger.debug(f"Welcome message sent in thread {thread.name}")

    except Exception as e:
        logger.error(f"Error in on_raw_reaction_add: {e}", exc_info=True)


# ----------------------------
# Run the bot_test
# ----------------------------
if __name__ == "__main__":
    bot.run(TOKEN)
