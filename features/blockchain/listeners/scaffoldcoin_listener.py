# features/blockchain/listeners/scaffoldcoin_listener.py

import os
import time
import json
from pathlib import Path
from dotenv import load_dotenv
from web3 import Web3
from features.blockchain.logging_auditing.blockchain_logger import BlockchainLogger

# ----------------------------
# Project paths & logger
# ----------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")

WEB3_PROVIDER_URI = os.getenv("WEB3_PROVIDER_URI")
if not WEB3_PROVIDER_URI:
    raise RuntimeError("WEB3_PROVIDER_URI not set in environment")

ARTIFACTS_DIR = PROJECT_ROOT / "features" / "blockchain" / "compilation_artifacts"
DEPLOYMENT_RECORD = ARTIFACTS_DIR / "deployment_record.json"

logger = BlockchainLogger(deployment_record_file=DEPLOYMENT_RECORD)

print(f"[DEBUG] PROJECT_ROOT: {PROJECT_ROOT}")
print(f"[DEBUG] ARTIFACTS_DIR: {ARTIFACTS_DIR}")
print(f"[DEBUG] DEPLOYMENT_RECORD exists: {DEPLOYMENT_RECORD.exists()}")
print(f"[DEBUG] WEB3_PROVIDER_URI loaded: {WEB3_PROVIDER_URI[:20]}...")

# ----------------------------
# Connect to blockchain
# ----------------------------
w3 = Web3(Web3.HTTPProvider(WEB3_PROVIDER_URI))
print(f"[DEBUG] Connected to blockchain: {w3.is_connected()}")

# ----------------------------
# Load contract ABI & address
# ----------------------------
SC_JSON_FILE = ARTIFACTS_DIR / "ScaffoldCoin.json"
if not SC_JSON_FILE.exists():
    raise FileNotFoundError(f"{SC_JSON_FILE} not found")

with open(SC_JSON_FILE, "r") as f:
    compiled = json.load(f)

SCAFFOLDCOIN_ABI = compiled["contracts"]["ScaffoldCoin.sol"]["ScaffoldCoin"]["abi"]

if not DEPLOYMENT_RECORD.exists():
    raise FileNotFoundError(f"{DEPLOYMENT_RECORD} not found")

with open(DEPLOYMENT_RECORD, "r") as f:
    deployment = json.load(f)

SCAFFOLDCOIN_ADDRESS = deployment["ScaffoldCoin"]["address"]

contract = w3.eth.contract(address=SCAFFOLDCOIN_ADDRESS, abi=SCAFFOLDCOIN_ABI)
print(f"[DEBUG] Contract loaded at {SCAFFOLDCOIN_ADDRESS}")
print("Starting ScaffoldCoin listener on testnet...")

# ----------------------------
# Event handling
# ----------------------------
def handle_event(event):
    tx_hash = event["transactionHash"].hex()
    from_addr = event["args"]["from"]
    to_addr = event["args"]["to"]
    value = event["args"]["value"]

    logger.log_event(
        event_type="Transfer",
        contract="ScaffoldCoin",
        tx_hash=tx_hash,
        details={"from": from_addr, "to": to_addr, "value": value},
    )

    print(f"[DEBUG] Logged Transfer: {tx_hash} {from_addr} -> {to_addr} : {value}")

# ----------------------------
# Polling for new events
# ----------------------------
def log_new_transfers(poll_interval=5):
    event_filter = contract.events.Transfer.create_filter(from_block="latest")
    print("[DEBUG] Event filter created, polling for new transfers...")

    while True:
        try:
            for event in event_filter.get_new_entries():
                handle_event(event)
            time.sleep(poll_interval)
        except Exception as e:
            print(f"[ERROR] Exception during event polling: {e}")
            time.sleep(poll_interval)

# ----------------------------
# Entry point
# ----------------------------
if __name__ == "__main__":
    log_new_transfers()
