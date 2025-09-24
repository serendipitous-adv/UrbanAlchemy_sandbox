from pathlib import Path
from web3 import Web3
import json
import asyncio
import os

# ------------------------------
# Environment & contract setup
# ------------------------------
# Expected environment variables:
# - RPC_URL: Polygon node RPC endpoint
# - PRIVATE_KEY: Bot wallet private key
# - CONTRACT_ADDRESS: Deployed ScaffoldCoin contract address
# - CONTRACT_ABI_PATH: Path to ScaffoldCoin ABI JSON

RPC_URL = os.getenv("RPC_URL")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")
CONTRACT_ABI_PATH = os.getenv("CONTRACT_ABI_PATH", "features/blockchain/contracts/ScaffoldCoin.json")

# Initialize Web3 and account
w3 = Web3(Web3.HTTPProvider(RPC_URL))
account = w3.eth.account.from_key(PRIVATE_KEY)

# Load contract ABI
with open(CONTRACT_ABI_PATH, "r") as f:
    abi = json.load(f)["abi"]

contract = w3.eth.contract(
    address=Web3.to_checksum_address(CONTRACT_ADDRESS),
    abi=abi
)

# ------------------------------
# Async token transfer
# ------------------------------
async def send_tokens(wallet_address: str, amount: float):
    """
    Send tokens from bot_test wallet to a recipient on Polygon.

    Args:
        wallet_address (str): Destination wallet address.
        amount (float): Number of tokens to send (converted to 18 decimals).

    Raises:
        Exception: If the transaction fails.

    Usage:
        await send_tokens("0x1234...abcd", 10.5)
    """
    token_amount = int(amount * 10**18)  # Convert to token units (18 decimals)
    to_address = Web3.to_checksum_address(wallet_address)

    # Build transaction
    tx = contract.functions.transfer(to_address, token_amount).build_transaction({
        "from": account.address,
        "nonce": w3.eth.get_transaction_count(account.address),
        "gas": 100_000,  # adjust as needed
        "gasPrice": w3.to_wei("2", "gwei")
    })

    # Sign transaction
    signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)

    # Send transaction asynchronously
    loop = asyncio.get_event_loop()
    tx_hash = await loop.run_in_executor(None, lambda: w3.eth.send_raw_transaction(signed_tx.rawTransaction))

    # Wait for confirmation asynchronously
    receipt = await loop.run_in_executor(None, lambda: w3.eth.wait_for_transaction_receipt(tx_hash))

    if receipt.status != 1:
        raise Exception(f"Transaction failed: {tx_hash.hex()}")

    print(f"[Polygon] Sent {amount} 🪜SCAF to {wallet_address}, tx hash: {tx_hash.hex()}")
