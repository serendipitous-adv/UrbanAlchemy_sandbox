"""
Update BlockchainLogger for ScaffoldCoin
----------------------------------------
This script reads the existing compiled JSON and logs the deployment record
to BlockchainLogger. It does NOT compile or redeploy the contract.

Usage:
    python compile_scaffoldcoin.py
"""

from pathlib import Path
from features.blockchain.logging_auditing.blockchain_logger import blockchain_logger
from features.blockchain.logging_auditing.blockchain_logger import blockchain_logger as logger

# ----------------------------
# Verbose prints
# ----------------------------
def vprint(message: str):
    print(f"[LOGGER] {message}")

# ----------------------------
# Paths
# ----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent.parent
vprint(f"Base directory: {BASE_DIR}")

BUILD_DIR = BASE_DIR / "features" / "blockchain" / "contracts" / "build"
vprint(f"Build directory: {BUILD_DIR}")

COMPILED_JSON = BUILD_DIR / "ScaffoldCoin.json"
vprint(f"Compiled JSON file: {COMPILED_JSON}")

if not COMPILED_JSON.exists():
    raise FileNotFoundError(f"❌ Compiled JSON not found at {COMPILED_JSON}")

# ----------------------------
# Deployed contract info
# ----------------------------
DEPLOYED_ADDRESS = "0xYourTestnetAddressHere"  # <-- replace with actual testnet address
CONTRACT_NAME = "ScaffoldCoin"
SOURCE_FILE = "ScaffoldCoin.sol"

vprint(f"Contract name: {CONTRACT_NAME}")
vprint(f"Source file: {SOURCE_FILE}")
vprint(f"Deployed address: {DEPLOYED_ADDRESS}")

# ----------------------------
# Log deployment
# ----------------------------
vprint("Logging deployment to BlockchainLogger...")
record_path = blockchain_logger.log_deployment(
    contract_name=CONTRACT_NAME,
    source_file=SOURCE_FILE,
    deployed_address=DEPLOYED_ADDRESS,
    compiled_json_path=str(COMPILED_JSON)
)

vprint(f"✅ Deployment record saved at {record_path}")
