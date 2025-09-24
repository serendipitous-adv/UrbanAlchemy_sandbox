# features/rewards/rewards.py
"""
Centralized Rewards Manager
---------------------------

Provides a crash-safe, persistent singleton for all player rewards.
"""

import os
import json
import tempfile
from pathlib import Path

REWARDS_FILE = Path("data/player_rewards.json")


class RewardsManager:
    def __init__(self, file_path: str | None = None):
        """
        Initialize a RewardsManager with persistence.

        If UA_TEST_MODE=1, writes to a tmp file.
        """
        if file_path is not None:
            self._file_path = Path(file_path)
        elif os.getenv("UA_TEST_MODE") == "1":
            self._file_path = Path(tempfile.gettempdir()) / "test_rewards.json"
        else:
            self._file_path = REWARDS_FILE

        self.player_rewards: dict[str, float] = {}
        self._load_rewards()

    def add_reward(self, user_id: str, amount: float) -> None:
        prev = self.player_rewards.get(user_id, 0.0)
        self.player_rewards[user_id] = prev + amount
        self._save_rewards()
        print(f"[DEBUG][ADD_REWARD] Before={prev}, Adding={amount}, After={self.player_rewards[user_id]}")

    def get_reward(self, user_id: str) -> float:
        return self.player_rewards.get(user_id, 0.0)

    def reset_rewards(self) -> None:
        """
        Reset all player rewards to an empty state.
        Persists immediately.
        """
        self.player_rewards.clear()
        self._save_rewards()
        print("[DEBUG][RESET] Rewards cleared and persisted.")

    def _load_rewards(self) -> None:
        """Internal: load from JSON if exists."""
        if self._file_path.exists():
            with open(self._file_path, "r") as f:
                self.player_rewards = json.load(f)

    def load_rewards(self) -> None:
        """Public: force reload from disk (used in tests)."""
        self._load_rewards()

    def _save_rewards(self) -> None:
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._file_path, "w") as f:
            json.dump(self.player_rewards, f)
        print(f"[DEBUG][SAVE] Rewards saved to {self._file_path} | Current={self.player_rewards}")


# Singleton instance
rewards_manager = RewardsManager()
