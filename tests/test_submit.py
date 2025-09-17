# tests/test_submit.py

import unittest
from features.rewards import add_reward, get_reward, reset_rewards

class TestSubmit(unittest.TestCase):

    def setUp(self):
        reset_rewards()

    def test_submit_adds_reward(self):
        add_reward("userX", 1.5)
        self.assertEqual(get_reward("userX"), 1.5)

if __name__ == "__main__":
    unittest.main()
