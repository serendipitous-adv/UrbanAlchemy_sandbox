# features/microquests/attempts_manager.py
import json
from pathlib import Path
from datetime import datetime, timezone

ATTEMPTS_FILE = Path("data/thread_attempts.json")

class AttemptsManager:
    def __init__(self):
        self.thread_attempts = {}  # thread_id -> attempt dict
        self._file_path = ATTEMPTS_FILE
        self.load_attempts()

    def add_attempt(self, thread_id, player_id, quest_id, reward):
        """Add a new active attempt for a thread."""
        self.thread_attempts[thread_id] = {
            "player_id": player_id,
            "quest_id": quest_id,
            "reward": reward,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        self.save_attempts()

    def get_attempt(self, thread_id):
        return self.thread_attempts.get(thread_id)

    def remove_attempt(self, thread_id):
        if thread_id in self.thread_attempts:
            del self.thread_attempts[thread_id]
            self.save_attempts()

    def save_attempts(self):
        ATTEMPTS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(self._file_path, "w") as f:
            json.dump(self.thread_attempts, f, indent=2)

    def load_attempts(self):
        if self._file_path.exists():
            with open(self._file_path, "r") as f:
                self.thread_attempts = json.load(f)

    def reset_attempts(self):
        """Clear all attempts (for tests or bot_test reset)."""
        self.thread_attempts.clear()
        self.save_attempts()


# Singleton instance
attempts_manager = AttemptsManager()
