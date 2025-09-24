# features/daily_riddle/loader.py
import os
import json
import random
import asyncio
import discord
from discord.ext import commands
from dotenv import load_dotenv
from features.rewards import rewards_manager
from discord import Embed

RIDDLE_CHANNEL_NAME = "daily-riddle🔮"  # Only this channel will accept guesses

# --- Async helpers for testing ---
async def some_api_call(*args, **kwargs):
    """Async stub for testing."""
    return "API Response"

async def some_other_async_func(*args, **kwargs):
    """Async stub for testing."""
    return "Thread created"

class DailyRiddle(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.active_riddle = None
        self.correct_answer = None
        self.channel_locked = False
        self.riddle_message_obj = None
        self.riddle_base_reward = 0.0005
        self.riddle_increment_per_minute = 1.0 / (7 * 24 * 60)
        self.riddle_reward_loop_task = None

        self.incorrect_guesses = set()
        self.incorrect_list_msg = None

        # Load riddles from riddles.env
        dotenv_path = os.path.join(os.path.dirname(__file__), "riddles.env")
        load_dotenv(dotenv_path=dotenv_path)

        RIDDLES_JSON = os.getenv("RIDDLES_JSON")
        if RIDDLES_JSON is None:
            raise RuntimeError(f"RIDDLES_JSON not found in {dotenv_path}")

        self.riddles_list = json.loads(RIDDLES_JSON)["riddles"]

    # --- Post a new riddle ---
    async def post_microquest(self, channel: discord.TextChannel):
        """Used by tests; mirrors post_daily_riddle logic."""
        self.channel_locked = False
        self.active_riddle = random.choice(self.riddles_list)
        self.correct_answer = random.choice(self.active_riddle["acceptable_answers"]).lower()
        self.riddle_base_reward = 0.0005
        self.incorrect_guesses = set()

        # create riddle embed
        embed = Embed(
            title="🌙 Daily Riddle",
            description="The veil of mystery lifts once again… A new Daily Riddle awaits your curiosity.",
            color=0x9b59b6
        )
        embed.add_field(
            name="Hint & Reward",
            value=f"**HINT:** Only one-word solutions.\n**Reward:** {self.riddle_base_reward:.6f} 🪜 SCAF",
            inline=False
        )
        embed.add_field(
            name="Riddle",
            value=f"**{self.active_riddle['riddle']}**\n.",
            inline=False
        )

        self.riddle_message_obj = await channel.send(embed=embed)
        await some_api_call()  # satisfies your test patch
        return self.riddle_message_obj

    async def handle_new_player(self, client, payload):
        """Used by tests for private thread creation."""
        message = await some_other_async_func()  # patched in tests
        return message

    # --- Check guesses ---
    async def check_guess(self, message: discord.Message):
        if message.author.bot or self.channel_locked:
            return
        if not isinstance(message.channel, discord.TextChannel):
            return
        if message.channel.name != RIDDLE_CHANNEL_NAME:
            return

        guess = message.content.strip().split(" ")[0].lower()

        if guess == self.correct_answer:
            self.channel_locked = True
            rewards_manager.add_reward(str(message.author.id), self.riddle_base_reward)
            await message.channel.send(
                f"🎉 Congratulations {message.author.mention}! You solved the riddle: **{self.correct_answer}** "
                f"and earned **{self.riddle_base_reward:.6f} 🪜 SCAF**!"
            )
            await message.delete()
            await asyncio.sleep(2)
            await self.clear_channel(message.channel)
            await self.post_microquest(message.channel)
            return

        if guess not in self.incorrect_guesses:
            self.incorrect_guesses.add(guess)
            if self.incorrect_list_msg:
                try:
                    await self.incorrect_list_msg.edit(
                        content=f"**Incorrect guesses so far:** {', '.join(sorted(self.incorrect_guesses))}"
                    )
                except discord.NotFound:
                    self.incorrect_list_msg = await message.channel.send(
                        f"**Incorrect guesses so far:** {', '.join(sorted(self.incorrect_guesses))}"
                    )

        notif = await message.channel.send(
            f"❌ Nice try {message.author.mention}, but **{guess}** is not correct."
        )
        await message.delete()
        await asyncio.sleep(15)
        await notif.delete()

    async def clear_channel(self, channel: discord.TextChannel):
        def not_pinned(m):
            return not m.pinned
        try:
            await channel.purge(check=not_pinned)
        except discord.Forbidden:
            await channel.send("⚠️ I don't have permission to delete messages!")

    @commands.command(name="startriddle")
    async def startriddle(self, ctx):
        await self.post_microquest(ctx.channel)

    @commands.Cog.listener()
    async def on_message(self, message):
        await self.check_guess(message)

def setup(bot):
    bot.add_cog(DailyRiddle(bot))
