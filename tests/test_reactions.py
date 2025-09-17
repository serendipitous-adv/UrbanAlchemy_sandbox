# tests/test_reactions.py
import unittest
from tests.helpers import MockCtx

class TestReactions(unittest.TestCase):
    def test_dummy(self):
        ctx = MockCtx()
        import asyncio

        async def run():
            await ctx.send("Hello mock!")

        asyncio.run(run())
        print(f"[TestReactions] Messages: {ctx.sent_messages}")
        self.assertIn("Hello mock!", ctx.sent_messages)

if __name__ == "__main__":
    unittest.main()
