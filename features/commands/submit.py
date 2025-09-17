"""
UrbanAlchemy Submit Command
----------------------------

Handles microquest submissions and updates rewards via centralized RewardsManager.
"""

import asyncio
from datetime import datetime, timezone
from discord.ext import commands
from discord import Embed
from features.microquests import data, loader
from features.rewards import rewards_manager  # ✅ Correct singleton import

LOG_CHANNEL_NAME = "log"


class Submit(commands.Cog):
    """Cog to handle player submissions for microquests."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="submit")
    async def submit(self, ctx: commands.Context):
        """Handles submission of a microquest by a player."""
        thread = ctx.channel
        user = ctx.author

        # ----------------------------
        # Check active thread attempt
        # ----------------------------
        attempt = data.THREAD_ATTEMPTS.get(thread.id)
        if not attempt or attempt["player_id"] != user.id:
            await ctx.send("⚠️ You haven't started this microquest yet or this is not your thread.")
            print(f"[DEBUG][Submit] No active attempt for user {user.id} in thread {thread.id}")
            return

        # ----------------------------
        # Collect proof texts and attachments
        # ----------------------------
        proof_texts, attachments = [], []
        async for msg in thread.history(oldest_first=True, limit=None):
            if msg.author.id == user.id and not msg.content.startswith("!submit"):
                if msg.content.strip():
                    proof_texts.append(f"- {msg.content}")
                attachments.extend(msg.attachments)

        # ----------------------------
        # Generate unique attempt ID
        # ----------------------------
        unique_id = f"{attempt['quest_id']}-{user.id}-{attempt['timestamp'].isoformat()}"
        reward_display = f"{attempt['reward']} 🪜 SCAF"

        # ----------------------------
        # Create summary embed
        # ----------------------------
        embed = Embed(
            title="Quest Completed",
            description=f"**{user.display_name}** completed {attempt['quest_id']}",
            color=0x00FF00,
            timestamp=datetime.now(timezone.utc)
        )
        embed.add_field(name="Reward", value=reward_display, inline=False)
        embed.add_field(name="Unique Attempt ID", value=unique_id, inline=False)
        if proof_texts:
            embed.add_field(name="Proofs", value="\n".join(proof_texts[:5]), inline=False)
        for att in attachments[:3]:
            embed.set_image(url=att.url)

        # ----------------------------
        # Send embed to log channel
        # ----------------------------
        log_channel = next((ch for ch in ctx.guild.text_channels if ch.name == LOG_CHANNEL_NAME), None)
        if log_channel:
            await log_channel.send(embed=embed)
            await ctx.send(f"✅ Submission logged in {log_channel.mention}! Well done {user.mention}.")
        else:
            await ctx.send(f"⚠️ Log channel '{LOG_CHANNEL_NAME}' not found.")

        # ----------------------------
        # Update rewards via Rewards Manager
        # ----------------------------
        user_id_str = str(user.id)

        print(f"[DEBUG][Submit] rewards_manager: {rewards_manager}")
        print(f"[DEBUG][Submit] type: {type(rewards_manager)}")
        print(f"[DEBUG][Submit] has add_reward: {hasattr(rewards_manager, 'add_reward')}")
        print(f"[DEBUG][Submit] current rewards dict: {rewards_manager.player_rewards}")

        try:
            current_total = rewards_manager.get_reward(user_id_str)
            print(f"[DEBUG][Submit] Current total before adding: {current_total}")

            new_total = rewards_manager.add_reward(user_id_str, attempt["reward"])
            print(f"[DEBUG][Submit] Added {attempt['reward']} SCAF to user {user_id_str}. New total: {new_total}")
        except Exception as e:
            print(f"[ERROR][Submit] Failed to add reward for {user_id_str}: {e}")

        # ----------------------------
        # Remove active thread attempt
        # ----------------------------
        del data.THREAD_ATTEMPTS[thread.id]
        print(f"[DEBUG][Submit] Removed active attempt for thread {thread.id}")

        # ----------------------------
        # Optionally update global participation
        # ----------------------------
        data.ACTIVE_ATTEMPTS.setdefault(attempt['quest_id'], set()).add(user.id)
        print(f"[DEBUG][Submit] Updated ACTIVE_ATTEMPTS for quest {attempt['quest_id']}")
