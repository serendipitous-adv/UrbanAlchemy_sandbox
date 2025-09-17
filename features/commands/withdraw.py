"""
UrbanAlchemy Withdraw Command
----------------------------

Handles withdrawals of 🪜SCAF tokens to a user's blockchain wallet.
"""

from discord.ext import commands
from typing import Callable
from features.rewards.rewards import rewards_manager  # ✅ Correct singleton import
from features.blockchain import send_tokens  # Async contract transfer


class Withdraw(commands.Cog):
    """Cog to handle blockchain withdrawals of 🪜SCAF tokens."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="withdraw")
    async def withdraw(self, ctx: commands.Context, amount: float, wallet_address: str):
        """Withdraw accrued 🪜SCAF tokens to a blockchain wallet."""
        user_id_str = str(ctx.author.id)

        # Debug prints
        print(f"[DEBUG][Withdraw] User {user_id_str} requested withdrawal of {amount}")
        print(f"[DEBUG][Withdraw] rewards_manager object: {rewards_manager}")
        print(f"[DEBUG][Withdraw] has add_reward: {hasattr(rewards_manager, 'add_reward')}")
        print(f"[DEBUG][Withdraw] current balance: {rewards_manager.get_reward(user_id_str)}")

        await self._withdraw_logic(user_id_str, amount, wallet_address, ctx.send)

    async def _withdraw_logic(
        self, user_id: str, amount: float, wallet_address: str, send_fn: Callable[[str], None]
    ):
        """Core withdrawal workflow with optimistic deduction and rollback."""
        current_balance = rewards_manager.get_reward(user_id)
        print(f"[DEBUG][Withdraw] Checking if {amount} <= {current_balance}")

        if current_balance < amount:
            await send_fn(
                f"⚠️ Insufficient balance: You have {current_balance:.4f} 🪜SCAF, requested {amount:.4f}"
            )
            return

        # Deduct first (optimistic concurrency)
        rewards_manager.add_reward(user_id, -amount)
        new_balance = rewards_manager.get_reward(user_id)
        print(f"[DEBUG][Withdraw] Deducted {amount} from user {user_id}. New balance: {new_balance}")

        try:
            await send_tokens(wallet_address, amount)
            await send_fn(f"✅ Withdrawal of {amount:.4f} 🪜SCAF to `{wallet_address}` successful!")
            print(f"[DEBUG][Withdraw] Transfer success for user {user_id} → {wallet_address}")
        except Exception as e:
            # Refund on failure
            rewards_manager.add_reward(user_id, amount)
            await send_fn(f"⚠️ Withdrawal failed: {e}. Amount refunded.")
            print(f"[DEBUG][Withdraw] Transfer failed for user {user_id}. Refunded {amount}. Error: {e}")
            print(f"[DEBUG][Withdraw] Balance after refund: {rewards_manager.get_reward(user_id)}")
