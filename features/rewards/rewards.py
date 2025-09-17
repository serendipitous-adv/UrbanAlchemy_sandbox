# features/rewards/rewards.py
"""
Centralized Rewards Manager
---------------------------

Provides a crash-safe, persistent singleton for all player rewards.
"""

from pathlib import Path
import json
import os  # needed for fsync

REWARDS_FILE = Path("data/player_rewards.json")


class RewardsManager:
    def __init__(self):
        self.file_path = REWARDS_FILE
        self.player_rewards = self._load_rewards()

    # ------------------------------
    # Internal helpers
    # ------------------------------
    def _load_rewards(self) -> dict:
        """Load rewards from disk if available, else return empty dict."""
        if self.file_path.exists():
            try:
                with open(self.file_path, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[ERROR][RewardsManager] Failed to load rewards file: {e}")
        return {}

    def _save_rewards(self):
        """Persist rewards to disk safely, with debug info."""
        with open(self.file_path, "w") as f:
            json.dump(self.player_rewards, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        print(f"[DEBUG][SAVE] Rewards saved to {self.file_path} | Current dict: {self.player_rewards}")

    def add_reward(self, user_id: str, amount: float) -> float:
        """Add reward to a user and save to disk, with debug info."""
        old_total = self.player_rewards.get(user_id, 0.0)
        self.player_rewards[user_id] = old_total + amount
        print(f"[DEBUG][ADD_REWARD] Before: {old_total}, Adding: {amount}, After: {self.player_rewards[user_id]}")
        self._save_rewards()
        return self.player_rewards[user_id]

    def get_reward(self, user_id: str) -> float:
        """Get the current reward balance for a user."""
        return self.player_rewards.get(user_id, 0.0)

    def reset_rewards(self) -> None:
        """Reset all rewards (testing only)."""
        self.player_rewards = {}
        self._save_rewards()


# ------------------------------
# Singleton instance
# ------------------------------
rewards_manager = RewardsManager()
