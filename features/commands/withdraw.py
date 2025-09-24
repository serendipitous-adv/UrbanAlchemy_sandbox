# features/commands/withdraw.py
from discord.ext import commands
from typing import Callable, Dict, Awaitable
from datetime import datetime, timedelta
from collections import defaultdict
from asyncio import Lock
from features.rewards.rewards import rewards_manager as default_rewards_manager
from features.blockchain.scripts.send_tokens import send_tokens


class Withdraw(commands.Cog):
    """Cog to handle blockchain withdrawals of 🪜SCAF tokens.

    Features:
    - 24-hour cooldown per user
    - Refunds if blockchain transfer fails
    - Concurrency-safe per user
    """

    def __init__(self, bot: commands.Bot = None, rewards_mgr=None):
        """
        Initialize the Withdraw cog.

        Args:
            bot: Discord bot_test instance (optional for testing)
            rewards_mgr: Optional rewards manager (for testing). Defaults to the live rewards_manager.
        """
        self.bot = bot
        self.rewards_manager = rewards_mgr or default_rewards_manager

        # In-memory dict to track last withdrawal timestamps: user_id -> datetime
        self.last_withdrawal_time: Dict[str, datetime] = {}

        # Locks per user to prevent double debits in concurrent requests
        self.user_locks: Dict[str, Lock] = defaultdict(Lock)

    @commands.command(name="withdraw")
    async def withdraw(self, ctx: commands.Context, amount: str, wallet_address: str):
        """
        Command to request a withdrawal.

        Args:
            ctx: Discord command context
            amount: Amount to withdraw as string
            wallet_address: Blockchain wallet address
        """
        user_id_str = str(ctx.author.id)

        # --- Parse amount safely ---
        try:
            amount_float = float(amount.replace(",", "."))  # handle comma decimal separator
        except ValueError:
            await ctx.send(f"⚠️ Invalid amount format: `{amount}`. Use a number like `0.0001`.")
            return

        if amount_float <= 0:
            await ctx.send("⚠️ Withdrawal amount must be greater than 0.")
            return

        # --- Check last withdrawal timestamp ---
        now = datetime.utcnow()
        last_time = self.last_withdrawal_time.get(user_id_str)
        if last_time and now - last_time < timedelta(hours=24):
            remaining = timedelta(hours=24) - (now - last_time)
            hrs, rem = divmod(remaining.total_seconds(), 3600)
            mins = rem // 60
            await ctx.send(
                f"⚠️ You can only withdraw once every 24 hours. "
                f"Time remaining: {int(hrs)}h {int(mins)}m"
            )
            return

        print(f"[DEBUG][Withdraw] User {user_id_str} requested withdrawal of {amount_float}")
        print(f"[DEBUG][Withdraw] Current balance: {self.rewards_manager.get_reward(user_id_str)}")

        # --- Immediately set cooldown to prevent spam ---
        self.last_withdrawal_time[user_id_str] = now

        # --- Concurrency-safe withdrawal using per-user lock ---
        async with self.user_locks[user_id_str]:
            success = await self._withdraw_logic(user_id_str, amount_float, wallet_address, ctx.send)

            if not success:
                # Refund failed transfer and rollback cooldown
                self.last_withdrawal_time.pop(user_id_str, None)
                print(f"[DEBUG][Withdraw] Cooldown rolled back due to failed transfer for {user_id_str}")

    async def _withdraw_logic(
        self, user_id: str, amount: float, wallet_address: str, send_fn: Callable[[str], Awaitable[None]]
    ) -> bool:
        """
        Internal logic for processing a withdrawal.

        Args:
            user_id: Discord user ID string
            amount: Amount to withdraw
            wallet_address: Blockchain wallet address
            send_fn: Coroutine function to send messages to the user

        Returns:
            bool: True if transfer succeeded, False if failed (and refunded)
        """
        current_balance = self.rewards_manager.get_reward(user_id)
        print(f"[DEBUG][Withdraw] Checking if {amount} <= {current_balance}")

        if current_balance < amount:
            await send_fn(
                f"⚠️ Insufficient balance: You have {current_balance:.4f} 🪜SCAF, requested {amount:.4f}"
            )
            return False

        # Deduct first (optimistic tally)
        self.rewards_manager.add_reward(user_id, -amount)
        new_balance = self.rewards_manager.get_reward(user_id)
        print(f"[DEBUG][Withdraw] Deducted {amount} from user {user_id}. New balance: {new_balance}")

        try:
            # Attempt blockchain transfer
            tx_hash = await send_tokens(wallet_address, amount)
            await send_fn(
                f"✅ Withdrawal of {amount:.4f} 🪜SCAF to `{wallet_address}` successful!\n"
                f"Transaction hash: `{tx_hash}`\n"
                f"New balance: {new_balance:.4f}"
            )
            print(f"[DEBUG][Withdraw] Transfer success for user {user_id} → {wallet_address}")
            return True

        except Exception as e:
            # Refund on failure
            self.rewards_manager.add_reward(user_id, amount)
            await send_fn(f"⚠️ Withdrawal failed: {e}. Amount refunded.")
            print(f"[DEBUG][Withdraw] Transfer failed for user {user_id}. Refunded {amount}. Error: {e}")
            print(f"[DEBUG][Withdraw] Balance after refund: {self.rewards_manager.get_reward(user_id)}")
            return False
