import os
import re
from dotenv import load_dotenv
from web3 import Web3
from solcx import compile_standard, install_solc, get_installed_solc_versions
import json

# ----------------------------
# Load .env
# ----------------------------
load_dotenv()

RPC_URL = os.getenv("POLYGON_RPC_URL")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
CHAIN_ID = int(os.getenv("CHAIN_ID", 80002))
DEPLOYER_ADDRESS = os.getenv("ACCOUNT_ADDRESS")

missing = [name for name, val in [("RPC_URL", RPC_URL), ("PRIVATE_KEY", PRIVATE_KEY), ("DEPLOYER_ADDRESS", DEPLOYER_ADDRESS)] if not val]
if missing:
    raise EnvironmentError(f"Missing required environment variables: {missing}")

# ----------------------------
# Web3 setup
# ----------------------------
w3 = Web3(Web3.HTTPProvider(RPC_URL))

if not w3.is_connected():
    raise ConnectionError("❌ Could not connect to testnet. Check POLYGON_RPC_URL.")

if w3.eth.chain_id != CHAIN_ID:
    raise ValueError(f"Chain ID mismatch! Expected {CHAIN_ID}, got {w3.eth.chain_id}")

print("✅ Connected to testnet, chain ID:", w3.eth.chain_id)

# ----------------------------
# Resolve contracts folder
# ----------------------------
script_dir = os.path.dirname(os.path.abspath(__file__))
contracts_dir = os.path.join(script_dir, "../contracts")
os.chdir(contracts_dir)  # <- Make relative imports work

contract_path = os.path.join(contracts_dir, "ScaffoldCoin.sol")
if not os.path.isfile(contract_path):
    raise FileNotFoundError(f"Contract file not found at: {contract_path}")

with open(contract_path, "r") as f:
    contract_source = f.read()

# ----------------------------
# Rewrite OpenZeppelin imports to relative paths
# ----------------------------
openzeppelin_path = os.path.join(contracts_dir, "openzeppelin").replace("\\", "/")
contract_source = re.sub(
    r'import\s+["\']@openzeppelin/contracts/(.+)["\'];',
    lambda m: f'import "{openzeppelin_path}/{m.group(1)}";',
    contract_source
)

# ----------------------------
# Check/install Solidity compiler version
# ----------------------------
pragma_match = re.search(r'pragma solidity\s+\^?([\d\.]+);', contract_source)
if not pragma_match:
    raise ValueError("Could not detect Solidity pragma version in contract.")
required_version = pragma_match.group(1)

if required_version not in get_installed_solc_versions():
    print(f"Installing Solidity compiler {required_version}...")
    install_solc(required_version)

# ----------------------------
# Compile contract
# ----------------------------
compiled_sol = compile_standard(
    {
        "language": "Solidity",
        "sources": {"ScaffoldCoin.sol": {"content": contract_source}},
        "settings": {"outputSelection": {"*": {"*": ["abi", "metadata", "evm.bytecode"]}}},
    },
    solc_version=required_version,
    allow_paths=contracts_dir
)

contract_id, contract_interface = next(iter(compiled_sol["contracts"]["ScaffoldCoin.sol"].items()))
abi = contract_interface["abi"]
bytecode = contract_interface["evm"]["bytecode"]["object"]

# ----------------------------
# Build deployment transaction
# ----------------------------
ScaffoldCoin = w3.eth.contract(abi=abi, bytecode=bytecode)
nonce = w3.eth.get_transaction_count(DEPLOYER_ADDRESS)

# Estimate gas and cap for budget
estimated_gas = ScaffoldCoin.constructor().estimate_gas({"from": DEPLOYER_ADDRESS})
gas_limit = min(estimated_gas + 50000, 2000000)  # buffer + cap at 2M

tx = ScaffoldCoin.constructor().build_transaction({
    "from": DEPLOYER_ADDRESS,
    "nonce": nonce,
    "gas": gas_limit,
    "gasPrice": w3.eth.gas_price,  # dynamic, meets network minimum
    "chainId": CHAIN_ID
})

# ----------------------------
# Sign and send transaction
# ----------------------------
signed_tx = w3.eth.account.sign_transaction(tx, private_key=PRIVATE_KEY)
tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
print("✅ Transaction sent. Hash:", w3.to_hex(tx_hash))

# ----------------------------
# Wait for receipt
# ----------------------------
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
print("✅ Contract deployed at address:", tx_receipt.contractAddress)
