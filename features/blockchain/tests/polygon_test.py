import os
from web3 import Web3
from solcx import compile_standard, install_solc, set_solc_version, get_installed_solc_versions
from dotenv import load_dotenv

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()
POLYGON_RPC_URL = os.getenv("POLYGON_RPC_URL")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")

if not POLYGON_RPC_URL:
    raise EnvironmentError(
        "POLYGON_RPC_URL not found. Make sure it is in your .env file."
    )
if not PRIVATE_KEY:
    raise EnvironmentError("PRIVATE_KEY not found in environment.")

# -----------------------------
# Connect to RPC
# -----------------------------
w3 = Web3(Web3.HTTPProvider(POLYGON_RPC_URL))
if not w3.is_connected():
    raise ConnectionError("Cannot connect to Polygon RPC.")

wallet_address = w3.eth.account.from_key(PRIVATE_KEY).address
print("✅ Connected to Amoy testnet.")
print(f"Wallet address: {wallet_address}")

# -----------------------------
# Solidity compiler setup
# -----------------------------
solc_version = "0.8.24"
if solc_version not in [str(v) for v in get_installed_solc_versions()]:
    install_solc(solc_version)
set_solc_version(solc_version)
print(f"✅ Using solc {solc_version}")

# -----------------------------
# Paths
# -----------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # features/blockchain
CONTRACTS_DIR = os.path.join(BASE_DIR, "contracts")
contract_path = os.path.join(CONTRACTS_DIR, "ScaffoldCoin.sol")

# -----------------------------
# Helper to read contract
# -----------------------------
def load_file(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Contract file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

contract_source = load_file(contract_path)

# -----------------------------
# Compile contract with proper allow_paths
# -----------------------------
compiled_sol = compile_standard(
    {
        "language": "Solidity",
        "sources": {"ScaffoldCoin.sol": {"content": contract_source}},
        "settings": {
            "outputSelection": {
                "*": {
                    "*": ["abi", "metadata", "evm.bytecode", "evm.bytecode.sourceMap"]
                }
            }
        },
    },
    allow_paths=os.path.abspath(CONTRACTS_DIR)  # absolute path ensures OpenZeppelin imports resolve
)

print("✅ Contract compiled successfully.")
