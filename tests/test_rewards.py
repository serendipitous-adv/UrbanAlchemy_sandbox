"""
UrbanAlchemy Rewards Tests
--------------------------

This test module validates the behavior of the UrbanAlchemy Rewards Manager
(features/rewards/rewards.py). It ensures that:

1. Rewards are added and accumulated correctly per user.
2. Multiple users’ rewards are tracked independently.
3. Rewards can be reset correctly.
4. Rewards persist to disk and survive simulated crashes or bot restarts.

Usage:
    Run this module directly:
        python -m unittest tests/test_rewards.py
"""

import unittest
from features.rewards import rewards as rewards_module

class TestRewards(unittest.TestCase):

    def setUp(self):
        """Reset rewards before each test to ensure a clean state."""
        rewards_module.reset_rewards()

    def test_add_and_get_reward(self):
        """Test that adding rewards increments correctly for a single user."""
        self.assertEqual(rewards_module.get_reward("user1"), 0.0)
        rewards_module.add_reward("user1", 5.0)
        self.assertEqual(rewards_module.get_reward("user1"), 5.0)
        rewards_module.add_reward("user1", 2.5)
        self.assertEqual(rewards_module.get_reward("user1"), 7.5)

    def test_multiple_users(self):
        """Test that rewards for multiple users are tracked independently."""
        rewards_module.add_reward("user1", 3.0)
        rewards_module.add_reward("user2", 4.5)
        self.assertEqual(rewards_module.get_reward("user1"), 3.0)
        self.assertEqual(rewards_module.get_reward("user2"), 4.5)

    def test_reset_rewards(self):
        """Test that resetting rewards clears all user data."""
        rewards_module.add_reward("user1", 10.0)
        rewards_module.reset_rewards()
        self.assertEqual(rewards_module.get_reward("user1"), 0.0)

    def test_persistence(self):
        """
        Test that rewards persist to JSON and survive a simulated crash.

        Steps:
        1. Add a reward.
        2. Clear the module-level dictionary to simulate a bot crash.
        3. Reload rewards from disk.
        4. Confirm the reward data is preserved.
        """
        rewards_module.add_reward("user_crash", 20.0)

        # Simulate crash by clearing memory in the module
        rewards_module.player_rewards = {}

        # Reload rewards from JSON
        rewards_module.load_rewards()

        # Check the value in the module
        self.assertEqual(rewards_module.player_rewards.get("user_crash", 0.0), 20.0)

if __name__ == "__main__":
    unittest.main()
