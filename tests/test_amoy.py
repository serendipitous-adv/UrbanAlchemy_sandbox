# tests/test_amoy.py
import os
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from dotenv import load_dotenv

# Load env variables
load_dotenv()
RPC_URL = os.getenv("POLYGON_RPC_URL")

def test_connection():
    assert RPC_URL, "❌ POLYGON_RPC_URL not set in .env"

    # Connect to Amoy testnet
    w3 = Web3(Web3.HTTPProvider(RPC_URL))

    # Inject POA middleware (needed for Amoy & other Polygon/Ethereum testnets)
    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)

    # Check connection
    assert w3.is_connected(), "❌ Web3 is not connected to Amoy"

    # Grab latest block number
    block_number = w3.eth.block_number
    print(f"✅ Connected to Amoy Testnet! Latest block: {block_number}")

    assert block_number > 0
