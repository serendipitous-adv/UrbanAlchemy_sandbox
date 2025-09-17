import os
from web3 import Web3
from solcx import compile_standard, install_solc, set_solc_version, get_installed_solc_versions
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

# Ensure Polygon RPC URL is set
POLYGON_RPC_URL = os.getenv("POLYGON_RPC_URL")
if not POLYGON_RPC_URL:
    raise EnvironmentError(
        "POLYGON_RPC_URL not found. Make sure it is in your .env file or exported in the environment."
    )

# -----------------------------
# Environment / RPC
# -----------------------------
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
w3 = Web3(Web3.HTTPProvider(POLYGON_RPC_URL))

if w3.is_connected():
    print("✅ Connected to Amoy testnet.")
    wallet_address = w3.eth.account.from_key(PRIVATE_KEY).address
    print(f"Wallet address: {wallet_address}")
else:
    raise ConnectionError("Cannot connect to Polygon RPC.")

# -----------------------------
# Solidity compiler setup
# -----------------------------
solc_version = "0.8.24"

# Ensure Solc is installed and set
if solc_version not in [str(v) for v in get_installed_solc_versions()]:
    install_solc(solc_version)
set_solc_version(solc_version)
print(f"✅ Using solc {solc_version}")

# -----------------------------
# Helper to read contract file
# -----------------------------
def load_file(path):
    full_path = os.path.abspath(path)
    if not os.path.exists(full_path):
        raise FileNotFoundError(f"Contract file not found: {full_path}")
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()

# -----------------------------
# Paths
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONTRACTS_DIR = os.path.join(BASE_DIR, "contracts")
contract_path = os.path.join(CONTRACTS_DIR, "ScaffoldCoin.sol")

# -----------------------------
# Load and compile contract
# -----------------------------
contract_source = load_file(contract_path)

# Patch: ensure OpenZeppelin imports inside contracts folder resolve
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
    allow_paths=CONTRACTS_DIR  # <-- critical to resolve local OpenZeppelin imports
)

print("✅ Contract compiled successfully.")
