import os
import json
from web3 import Web3
from dotenv import load_dotenv
from features.blockchain.logging_auditing.blockchain_logger import blockchain_logger as logger

# ----------------------------
# Load environment
# ----------------------------
load_dotenv()

RPC_URL = os.getenv("POLYGON_RPC_URL")
DEPLOYER_ADDRESS = os.getenv("ACCOUNT_ADDRESS")
CHAIN_ID = int(os.getenv("CHAIN_ID", 80002))
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")  # save this from deployment record

w3 = Web3(Web3.HTTPProvider(RPC_URL))
if not w3.is_connected():
    raise ConnectionError("❌ Could not connect to testnet")
if w3.eth.chain_id != CHAIN_ID:
    raise ValueError(f"Chain ID mismatch: expected {CHAIN_ID}, got {w3.eth.chain_id}")

print("✅ Connected to testnet, chain ID:", w3.eth.chain_id)

# ----------------------------
# Auto-find compiled contract JSON
# ----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
possible_paths = [
    os.path.join(BASE_DIR, "build", "ScaffoldCoin.json"),
    os.path.join(BASE_DIR, "features", "blockchain", "build", "ScaffoldCoin.json"),
    os.path.join(BASE_DIR, "features", "blockchain", "contracts", "build", "ScaffoldCoin.json"),
]

compiled_file = next((p for p in possible_paths if os.path.isfile(p)), None)
if not compiled_file:
    raise FileNotFoundError(f"Could not find compiled contract in expected locations:\n{possible_paths}")

print(f"✅ Found compiled contract at: {compiled_file}")

with open(compiled_file, "r", encoding="utf-8") as f:
    compiled_data = json.load(f)

# ----------------------------
# Extract ABI and bytecode
# ----------------------------
# Handle standard solcx output structure
contracts = compiled_data.get("contracts") or compiled_data.get("output", {}).get("contracts")
if not contracts:
    raise ValueError("❌ Compiled JSON has no 'contracts' field")

# Grab first contract (ScaffoldCoin)
contract_key = next(iter(contracts))
contract_interface = next(iter(contracts[contract_key].values()))
abi = contract_interface["abi"]
bytecode = contract_interface["evm"]["bytecode"]["object"]

# ----------------------------
# Load deployed contract
# ----------------------------
if not CONTRACT_ADDRESS:
    raise ValueError("Set CONTRACT_ADDRESS in .env from deployment record")

deployed_contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=abi)
print(f"✅ Contract loaded at {CONTRACT_ADDRESS}")

# ----------------------------
# Verify deployed bytecode
# ----------------------------
on_chain_bytecode = w3.eth.get_code(CONTRACT_ADDRESS).hex()
compiled_bytecode_prefix = "0x" + bytecode[:10]  # first few bytes
if on_chain_bytecode.startswith(compiled_bytecode_prefix):
    print("✅ Bytecode matches compiled contract (prefix check)")
else:
    print("⚠️ Bytecode mismatch! Check your deployment")

# Optional: print ABI for inspection
print(f"✅ ABI has {len(abi)} entries")
