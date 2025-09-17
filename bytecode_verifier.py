import os
import json
from web3 import Web3
from dotenv import load_dotenv

# -------------------------------
# Resolve project root + .env
# -------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Force project root to be UrbanAlchemy_sandbox
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if os.path.basename(PROJECT_ROOT) != "UrbanAlchemy_sandbox":
    PROJECT_ROOT = SCRIPT_DIR  # fallback

ENV_PATH = os.path.join(PROJECT_ROOT, ".env")

print(f"SCRIPT_DIR: {SCRIPT_DIR}")
print(f"PROJECT_ROOT: {PROJECT_ROOT}")
print(f"ENV_PATH: {ENV_PATH}")

# Load environment
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)
    print(f"✅ Loaded .env from {ENV_PATH}")
else:
    print(f"⚠️ .env file not found at {ENV_PATH}")

# -------------------------------
# Environment variables
# -------------------------------
POLYGON_RPC_URL = os.getenv("POLYGON_RPC_URL")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")
CHAIN_ID = os.getenv("CHAIN_ID", "80002")

if not POLYGON_RPC_URL:
    raise Exception("❌ POLYGON_RPC_URL not set in environment")
if not CONTRACT_ADDRESS:
    raise Exception("❌ CONTRACT_ADDRESS not set in environment")

# -------------------------------
# Web3 connection
# -------------------------------
w3 = Web3(Web3.HTTPProvider(POLYGON_RPC_URL))
if not w3.is_connected():
    raise Exception("❌ Failed to connect to network")

print(f"✅ Connected to network, chain ID: {w3.eth.chain_id}")

# -------------------------------
# Load compiled contract JSON
# -------------------------------
BUILD_PATH = os.path.join(PROJECT_ROOT, "features", "blockchain", "build", "scaffoldcoin.json")

if not os.path.exists(BUILD_PATH):
    raise FileNotFoundError(f"❌ File not found: {BUILD_PATH}")

with open(BUILD_PATH, "r") as f:
    compiled_sol = json.load(f)

contract_name = "ScaffoldCoin"

# -------------------------------
# Extract bytecode
# -------------------------------
try:
    local_bytecode = compiled_sol["contracts"][f"{contract_name}.sol"][contract_name]["evm"]["deployedBytecode"]["object"]
    print("⚡ Using deployedBytecode from compiler output")
except KeyError:
    print("⚠️ 'deployedBytecode' not found, using 'bytecode' and stripping constructor metadata")
    local_bytecode = compiled_sol["contracts"][f"{contract_name}.sol"][contract_name]["evm"]["bytecode"]["object"]

local_bytecode = local_bytecode.lower().replace("0x", "")
if len(local_bytecode) % 2 != 0:
    local_bytecode = local_bytecode[:-1]

# -------------------------------
# Fetch deployed bytecode
# -------------------------------
deployed_bytecode = w3.eth.get_code(Web3.to_checksum_address(CONTRACT_ADDRESS)).hex()
deployed_bytecode = deployed_bytecode.lower().replace("0x", "")

# -------------------------------
# Compare
# -------------------------------
if local_bytecode == deployed_bytecode:
    print("✅ Bytecode matches deployed contract!")
else:
    print("❌ Bytecode mismatch!")
    print(f"Deployed length: {len(deployed_bytecode)}")
    print(f"Local length:    {len(local_bytecode)}")

    for i in range(min(len(deployed_bytecode), len(local_bytecode))):
        if deployed_bytecode[i] != local_bytecode[i]:
            print(f"First mismatch at byte: {i}")
            break
