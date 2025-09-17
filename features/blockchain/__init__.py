# features/blockchain/__init__.py

import asyncio

async def send_tokens(wallet_address: str, amount: int):
    """
    Mock/stub function for sending tokens.
    Prints a debug message instead of actually calling the blockchain.
    """
    await asyncio.sleep(0.01)  # simulate async delay
    print(f"[MOCK][Test] send_tokens called with {wallet_address}, {amount}")
