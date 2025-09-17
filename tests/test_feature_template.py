# tests/test_feature_template.py
# -------------------------------
# Template for testing a feature in UrbanAlchemy_sandbox
# Includes reward reset, asyncio support, and mock objects.
# Copy and adapt for any new feature.

import unittest
import asyncio

# Import your feature modules here when needed
# Example:
# from features.commands import submit
# from features.rewards import add_reward, get_reward, reset_rewards


# -----------------------
# Mock classes
# -----------------------
class MockThread:
    """Mock Discord thread object."""

    def __init__(self, name):
        self.name = name
        self.archived = False

    async def edit(self, archived):
        """Simulate thread archiving."""
        self.archived = archived
        print(f"[MockThread] '{self.name}' archived: {self.archived}")


class MockUser:
    """Mock Discord user object."""

    def __init__(self, user_id, display_name="Tester"):
        self.id = user_id
        self.display_name = display_name


class MockCtx:
    """Mock Discord command context object."""

    def __init__(self, user_id, thread_name):
        self.author = MockUser(user_id)
        self.channel = MockThread(thread_name)

    async def send(self, message):
        """Simulate sending a message to Discord."""
        print(f"[MockCtx] Bot would send: {message}")


# -----------------------
# Test Case
# -----------------------
class TestFeatureTemplate(unittest.TestCase):
    def setUp(self):
        """Reset any global state (e.g., rewards, caches)."""
        self.user_id = 12345
        # Example if using rewards:
        # reset_rewards()

    def test_example_async(self):
        """Example async test. Replace with actual feature calls."""

        async def run_test():
            ctx = MockCtx(user_id=self.user_id, thread_name="feature-test-thread")

            # Example feature call:
            # await submit.handle_submission(ctx, "Test submission")

            # Example check:
            # total_reward = get_reward(self.user_id)
            # self.assertEqual(total_reward, 0.01)

        asyncio.run(run_test())


# -----------------------
# Standalone execution
# -----------------------
if __name__ == "__main__":
    unittest.main(verbosity=2)
