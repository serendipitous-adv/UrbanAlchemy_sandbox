from discord.ext import commands
from features.rewards.rewards import rewards_manager  # always the singleton


class Balance(commands.Cog):
    """Cog to handle player balance inquiries."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="balance")
    async def balance(self, ctx: commands.Context):
        user_id_str = str(ctx.author.id)
        total = rewards_manager.get_reward(user_id_str)
        await ctx.send(f"💰 {ctx.author.mention}, your accrued rewards: **{total:.4f} 🪜SCAF**")
        print(f"[DEBUG][Balance] User {user_id_str} checked balance: {total}")
