"""
UrbanAlchemy Discord Bot
----------------------------

Main entry point for the UrbanAlchemy bot.

Purpose:
- Manages Discord connections, intents, and event handling.
- Tracks microquest attempts and player rewards.
- Handles reaction-based thread creation for microquests.
- Supports submission (!submit) and balance (!balance) commands.

Notes:
- Rewards are persisted in 'data/player_rewards.json'.
- Microquests are loaded asynchronously from a designated database channel.
- Integrates with custom modules in `features.microquests`.
"""

import os
import json
import random
from datetime import datetime, timezone

import discord
from discord.ext import commands
from dotenv import load_dotenv

from features.microquests import loader, data
from features.rewards import rewards_manager  # singleton
from features.commands.submit import Submit

# ----------------------------
# Environment & constants
# ----------------------------
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN not found in .env")

LOG_CHANNEL_NAME = "log"

# ----------------------------
# Helper function
# ----------------------------
def get_channel_by_name(guild, name):
    return discord.utils.get(guild.text_channels, name=name)

# ----------------------------
# Custom Bot Class
# ----------------------------
class UrbanAlchemyBot(commands.Bot):
    async def setup_hook(self):
        # Setup cogs before on_ready
        await self.add_cog(Submit(self))
        print("[SETUP] Submit Cog added")

# ----------------------------
# Bot initialization
# ----------------------------
intents = discord.Intents.all()
bot = UrbanAlchemyBot(command_prefix="!", intents=intents)

print("rewards_manager:", rewards_manager)
print("has add_reward:", hasattr(rewards_manager, "add_reward"))

# ----------------------------
# on_ready: load microquests
# ----------------------------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")

    async def setup_microquests():
        mq = data.CURRENT_MICROQUEST
        if not mq:
            print("[on_ready] No current microquest loaded")
        else:
            print(f"[on_ready] Current microquest: {mq['title']}")

        for guild in bot.guilds:
            db_channel = get_channel_by_name(guild, "microquest-database")
            if db_channel:
                await loader.load_microquests_from_channel(db_channel)
            else:
                print(f"[loader] WARNING: microquest-database not found in guild {guild.name}")

        await loader.start_auto_refresh(bot)

    # Schedule async setup
    bot.loop.create_task(setup_microquests())

# ----------------------------
# Reactions: create threads
# ----------------------------
@bot.event
async def on_raw_reaction_add(payload):
    print(f"[DEBUG] Reaction detected: user={payload.user_id}, message={payload.message_id}, emoji={payload.emoji}")

    # Ignore bot's own reactions
    if payload.user_id == bot.user.id:
        print("[DEBUG] Reaction ignored: from bot itself")
        return

    guild = bot.get_guild(payload.guild_id)
    if not guild:
        print("[DEBUG] Guild not found")
        return

    board_channel = guild.get_channel(payload.channel_id)
    if not board_channel:
        print("[DEBUG] Board channel not found")
        return

    mq = data.CURRENT_MICROQUEST
    if not mq:
        print("[DEBUG] No current microquest loaded")
        return

    if payload.message_id != mq.get("message_id"):
        print(f"[DEBUG] Reaction not on current microquest message: {payload.message_id} != {mq.get('message_id')}")
        return

    if str(payload.emoji) != str(mq.get("emoji")):
        print(f"[DEBUG] Reaction emoji mismatch: {payload.emoji} != {mq.get('emoji')}")
        return

    member = guild.get_member(payload.user_id)
    if not member:
        print(f"[DEBUG] Member not found in guild: {payload.user_id}")
        return

    hidden_channel_name = "microquest-threads"
    hidden_channel = discord.utils.get(guild.text_channels, name=hidden_channel_name)
    if not hidden_channel:
        print(f"[DEBUG] Hidden thread channel '{hidden_channel_name}' not found; aborting thread creation")
        return

    # Create a dummy message to spin up a thread
    dummy_msg = await hidden_channel.send("‎")  # invisible character
    print(f"[DEBUG] Dummy message sent: {dummy_msg.id}")

    thread_name = f"{mq['title']} — {member.display_name}"
    thread = await dummy_msg.create_thread(name=thread_name, auto_archive_duration=1440)
    print(f"[DEBUG] Thread created: {thread.name} ({thread.id})")

    await dummy_msg.delete()
    print(f"[DEBUG] Dummy message deleted: {dummy_msg.id}")

    try:
        await thread.add_user(member)
        print(f"[DEBUG] Added {member.display_name} to thread {thread.name}")
    except Exception as e:
        print(f"[DEBUG] Failed to add {member.display_name}: {e}")

    # ----------------------------
    # Store live attempt in THREAD_ATTEMPTS
    # ----------------------------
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
    print(f"[DEBUG] THREAD_ATTEMPTS updated for thread {thread_id}")

    # ----------------------------
    # Update global participation per microquest
    # ----------------------------
    data.ACTIVE_ATTEMPTS.setdefault(quest_id, set()).add(player_id)
    print(f"[DEBUG] ACTIVE_ATTEMPTS updated for quest {quest_id}: {data.ACTIVE_ATTEMPTS[quest_id]}")

    # ----------------------------
    # Send welcome message
    # ----------------------------
    WELCOME_TEMPLATES = [
        "🌀 Welcome, adventurer! **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nBefore submitting with `!submit`, share any notes, photos, or observations you collected during the quest.",
        "🌿 Greetings! Quest: **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nTip: Include reflections, screenshots, or short logs here in the thread before using `!submit` to record your completion.",
        "⚔️ Step into the quest: **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nSuggested: write what you did, what you noticed, or attach images. Then finish by typing `!submit`.",
        "🌙 Path awaits: **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nUse this thread to document your process — text, files, or even emojis — before submitting with `!submit`.",
        "✨ Personal quest: **{title}** — {description}\nReward: {reward} 🪜 SCAF.\nShare any discoveries or outputs here, then complete the quest with `!submit` to earn your reward."
    ]
    reward_val = mq.get("reward", 0)
    welcome_msg = random.choice(WELCOME_TEMPLATES).format(
        title=mq['title'],
        description=mq.get('description', ''),
        reward=reward_val
    )
    await thread.send(f"👋 Welcome {member.mention}! {welcome_msg}")
    print(f"[DEBUG] Welcome message sent in thread {thread.name}")

# ----------------------------
# Balance command (temporary)
# ----------------------------
@bot.command(name="balance")
async def balance(ctx):
    """Fetch current balance from RewardsManager singleton."""
    user_id_str = str(ctx.author.id)
    total = rewards_manager.get_reward(user_id_str)
    await ctx.send(f"💰 {ctx.author.mention}, your accrued rewards: **{total:.4f} 🪜SCAF**")
    print(f"[DEBUG][Balance] User {ctx.author.id} balance fetched: {total}")


# ----------------------------
# Run the bot
# ----------------------------
bot.run(TOKEN)
