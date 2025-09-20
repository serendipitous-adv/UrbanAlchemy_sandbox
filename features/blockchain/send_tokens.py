# features/blockchain/send_tokens.py
import os
import asyncio
from web3 import Web3
from dotenv import load_dotenv
import json

load_dotenv()

WEB3_PROVIDER_URI = os.getenv("WEB3_PROVIDER_URI")
BOT_PRIVATE_KEY = os.getenv("BOT_PRIVATE_KEY")
BOT_PUBLIC_ADDRESS = os.getenv("BOT_PUBLIC_ADDRESS")
TOKEN_CONTRACT_ADDRESS = os.getenv("TOKEN_CONTRACT_ADDRESS")
CHAIN_ID = int(os.getenv("CHAIN_ID", 80002))  # Default to Amoy testnet

w3 = Web3(Web3.HTTPProvider(WEB3_PROVIDER_URI))

# Load ERC-20 ABI (replace with your actual SCAF ABI)
ERC20_ABI = json.loads('[{"constant":true,"inputs":[{"name":"_owner","type":"address"}],...}]')
token_contract = w3.eth.contract(address=TOKEN_CONTRACT_ADDRESS, abi=ERC20_ABI)


async def send_tokens(to_address: str, amount: float) -> str:
    """Send ERC-20 tokens from bot wallet to `to_address`."""
    try:
        token_amount = int(amount * (10 ** 18))  # Assuming 18 decimals

        nonce = w3.eth.get_transaction_count(BOT_PUBLIC_ADDRESS)

        tx = token_contract.functions.transfer(to_address, token_amount).build_transaction({
            'from': BOT_PUBLIC_ADDRESS,
            'nonce': nonce,
            'gas': 100_000,
            'gasPrice': w3.to_wei('1', 'gwei'),  # Polygon testnet
            'chainId': CHAIN_ID
        })

        signed_tx = w3.eth.account.sign_transaction(tx, BOT_PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

        # Wait for confirmation asynchronously
        loop = asyncio.get_event_loop()
        receipt = await loop.run_in_executor(None, w3.eth.wait_for_transaction_receipt, tx_hash)

        if receipt.status != 1:
            raise Exception(f"Transaction failed on-chain: {receipt}")

        print(f"[DEBUG][Blockchain] Sent {amount} SCAF to {to_address}, tx: {w3.to_hex(tx_hash)}")
        return w3.to_hex(tx_hash)

    except Exception as e:
        raise Exception(f"Blockchain transfer error: {e}")
