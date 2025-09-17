"""
mock_blockchain.py
-----------------
Mock blockchain interactions for testing.
"""

from typing import Any

def send_tokens(wallet_address: str, amount: float) -> bool:
    """
    Mock function for sending tokens.
    Always succeeds and prints debug info.

    Args:
        wallet_address (str): Target wallet address
        amount (float): Amount of tokens

    Returns:
        bool: Always True (simulated success)
    """
    print(f"[MOCK][Blockchain] Sending {amount} 🪜SCAF to {wallet_address}")
    return True
