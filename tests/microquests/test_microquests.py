# tests/microquests/test_microquests.py

import unittest
import features.microquests.data as mq_data

# Optional: import mock helpers for Discord-like context
from tests.helpers import MockUser, MockThread


class TestMicroquests(unittest.TestCase):
    """Unit tests for microquest data and basic mock interactions."""

    def setUp(self):
        """Detect if mq_data has real or dummy data."""
        if getattr(mq_data, "CURRENT_MICROQUEST", None):
            print("[TestMicroquests] Using live microquest data.")
        else:
            print("[TestMicroquests] Using dummy microquest data.")

    def test_data_import(self):
        """Ensure the microquests data module imports without error."""
        print("[TestMicroquests] mq_data imported successfully")

    def test_dummy(self):
        """
        Basic dummy test to simulate a user posting in a thread.
        Verifies mock objects behave as expected.
        """
        user = MockUser("Tester")
        channel = MockThread("mq-test-channel")
        channel.messages.append("Quest started")

        print(f"[TestMicroquests] User: {user.name}, Channel: {channel.name}")
        self.assertEqual(user.name, "Tester")
        self.assertIn("Quest started", channel.messages)

    def test_quests_structure(self):
        """
        Ensure that the microquests data module has at least one
        top-level attribute containing a list or dict of quests.
        """

        # Gather all top-level attributes
        quest_attrs = [
            getattr(mq_data, attr)
            for attr in dir(mq_data)
            if not attr.startswith("__")
        ]

        # Filter only non-empty lists or dicts
        valid_quests = [q for q in quest_attrs if isinstance(q, (list, dict)) and q]

        print(f"[TestMicroquests] Found top-level quest attributes: {valid_quests}")

        if not valid_quests:
            self.skipTest("No quests available in mq_data")

        # Normalize: pick the first quest dict
        first_quest = None
        for q in valid_quests:
            if isinstance(q, list) and q:
                first_quest = q[0]
                break
            elif isinstance(q, dict) and q:
                first_quest = q
                break

        self.assertIsNotNone(first_quest, "No valid quest found")
        self.assertIsInstance(first_quest, dict, "Each quest should be a dictionary with keys")


if __name__ == "__main__":
    unittest.main()
