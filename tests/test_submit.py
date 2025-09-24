# tests/test_submit.py

import unittest
from features.rewards import add_reward, get_reward, reset_rewards
import pytest
from unittest.mock import patch
from features.rewards import rewards_manager

# ----------------------------
# Fixture: isolate rewards for submit tests
# ----------------------------
@pytest.fixture(autouse=True)
def isolate_rewards_submit(monkeypatch):
    """
    Prevent RewardsManager from touching disk in submit tests.
    """
    rewards_manager.player_rewards = {}

    monkeypatch.setattr(rewards_manager, "_save_rewards", lambda: None)
    monkeypatch.setattr(rewards_manager, "_load_rewards", lambda: None)

    def add_reward_patch(user_id, amount):
        prev = rewards_manager.player_rewards.get(user_id, 0)
        rewards_manager.player_rewards[user_id] = prev + amount
        return rewards_manager.player_rewards[user_id]

    monkeypatch.setattr(rewards_manager, "add_reward", add_reward_patch)
    monkeypatch.setattr(rewards_manager, "get_reward", lambda user_id: rewards_manager.player_rewards.get(user_id, 0))

class TestSubmit(unittest.TestCase):

    def setUp(self):
        reset_rewards()

    def test_submit_adds_reward(self):
        add_reward("userX", 1.5)
        self.assertEqual(get_reward("userX"), 1.5)

if __name__ == "__main__":
    unittest.main()
