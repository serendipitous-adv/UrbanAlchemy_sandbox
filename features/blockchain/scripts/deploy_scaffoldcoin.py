import os
import re
import sys
import json
from pathlib import Path
from dotenv import load_dotenv
from web3 import Web3
from solcx import compile_standard, install_solc, get_installed_solc_versions
from features.blockchain.logging_auditing.blockchain_logger import blockchain_logger as logger
logger = BlockchainLogger()


# ----------------------------
# Project paths
# ----------------------------
# __file__ = .../features/blockchain/scripts/deploy_scaffoldcoin.py
project_root = Path(__file__).resolve().parents[3]  # UrbanAlchemy_sandbox
data_path = project_root / "data"

if not data_path.is_dir():
    raise FileNotFoundError(f"Data folder not found at {data_path}")

sys.path.insert(0, str(data_path))
try:
    import json_manager
except ModuleNotFoundError:
    raise ModuleNotFoundError(f"❌ Could not find json_manager in {data_path}")

# ----------------------------
# Load .env
# ----------------------------
load_dotenv(project_root / ".env")

RPC_URL = os.getenv("POLYGON_RPC_URL")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
CHAIN_ID = int(os.getenv("CHAIN_ID", 80002))
DEPLOYER_ADDRESS = os.getenv("ACCOUNT_ADDRESS")
EXISTING_CONTRACT_ADDRESS = os.getenv("EXISTING_CONTRACT_ADDRESS")
DEPLOY_NEW = os.getenv("DEPLOY_NEW", "False").lower() == "true"

missing = [
    name for name, val in [("RPC_URL", RPC_URL), ("PRIVATE_KEY", PRIVATE_KEY), ("ACCOUNT_ADDRESS", DEPLOYER_ADDRESS)]
    if not val
]
if missing:
    raise EnvironmentError(f"Missing required environment variables: {missing}")

# ----------------------------
# Web3 setup
# ----------------------------
w3 = Web3(Web3.HTTPProvider(RPC_URL))
if not w3.is_connected():
    raise ConnectionError("❌ Could not connect to network. Check POLYGON_RPC_URL.")
if w3.eth.chain_id != CHAIN_ID:
    raise ValueError(f"Chain ID mismatch! Expected {CHAIN_ID}, got {w3.eth.chain_id}")

print("✅ Connected to network, chain ID:", w3.eth.chain_id)

# ----------------------------
# Resolve contract
# ----------------------------
contracts_dir = project_root / "features" / "contracts"
contract_path = contracts_dir / "ScaffoldCoin.sol"

if not contract_path.is_file():
    raise FileNotFoundError(f"Contract file not found at: {contract_path}")

with open(contract_path, "r") as f:
    contract_source = f.read()

# Rewrite OpenZeppelin imports to relative paths
openzeppelin_path = contracts_dir / "openzeppelin"
contract_source = re.sub(
    r'import\s+["\']@openzeppelin/contracts/(.+)["\'];',
    lambda m: f'import "{openzeppelin_path}/{m.group(1)}";',
    contract_source
)

# ----------------------------
# Solidity compiler
# ----------------------------
pragma_match = re.search(r'pragma solidity\s+\^?([\d\.]+);', contract_source)
if not pragma_match:
    raise ValueError("Could not detect Solidity pragma version in contract.")
required_version = pragma_match.group(1)

if required_version not in get_installed_solc_versions():
    print(f"Installing Solidity compiler {required_version}...")
    install_solc(required_version)

compiled_sol = compile_standard(
    {
        "language": "Solidity",
        "sources": {"ScaffoldCoin.sol": {"content": contract_source}},
        "settings": {"outputSelection": {"*": {"*": ["abi", "metadata", "evm.bytecode"]}}},
    },
    solc_version=required_version,
    allow_paths=str(contracts_dir)
)

contract_id, contract_interface = next(iter(compiled_sol["contracts"]["ScaffoldCoin.sol"].items()))
abi = contract_interface["abi"]
bytecode = contract_interface["evm"]["bytecode"]["object"]

# ----------------------------
# Prepare contract instance
# ----------------------------
ScaffoldCoin = w3.eth.contract(abi=abi, bytecode=bytecode)
contract_address = None
deployment_block = 0

# ----------------------------
# Deploy new or use existing
# ----------------------------
if DEPLOY_NEW:
    print("🚀 Deploying new ScaffoldCoin contract...")
    nonce = w3.eth.get_transaction_count(DEPLOYER_ADDRESS)
    estimated_gas = ScaffoldCoin.constructor().estimate_gas({"from": DEPLOYER_ADDRESS})
    gas_limit = min(estimated_gas + 50000, 2000000)
    tx = ScaffoldCoin.constructor().build_transaction({
        "from": DEPLOYER_ADDRESS,
        "nonce": nonce,
        "gas": gas_limit,
        "gasPrice": w3.eth.gas_price,
        "chainId": CHAIN_ID
    })
    signed_tx = w3.eth.account.sign_transaction(tx, private_key=PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    print("✅ Transaction sent. Hash:", w3.to_hex(tx_hash))
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    contract_address = receipt.contractAddress
    deployment_block = receipt.blockNumber
    print("✅ Contract deployed at address:", contract_address)

    json_manager.append_blockchain_event({
        "action": "deploy",
        "contract": "ScaffoldCoin",
        "tx_hash": tx_hash.hex(),
        "deployer": DEPLOYER_ADDRESS,
        "block_number": deployment_block
    })
elif EXISTING_CONTRACT_ADDRESS:
    contract_address = EXISTING_CONTRACT_ADDRESS
    logs = json_manager.load(json_manager.BLOCKCHAIN_LOG_FILE)
    deploy_entries = [e for e in logs if e.get("action") == "deploy" and e.get("contract") == "ScaffoldCoin"]
    if deploy_entries:
        deployment_block = deploy_entries[-1]["block_number"]
    else:
        print("⚠️ Could not find deployment block in logs. Defaulting to block 0.")
        deployment_block = 0
    print("Using existing contract at", contract_address, "starting from block", deployment_block)
else:
    raise ValueError("Set EXISTING_CONTRACT_ADDRESS in .env or enable DEPLOY_NEW")

ScaffoldCoin = w3.eth.contract(address=contract_address, abi=abi)



tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

logger.log_deployment(
    contract_name="ScaffoldCoin",
    source_file="ScaffoldCoin.sol",
    deployed_address=tx_receipt.contractAddress,
    compiled_json_path="features/blockchain/compilation_artifacts/dummy_scaffoldcoin.json"  # update if needed
)

# ----------------------------
# Sync past events
# ----------------------------
def sync_past_events(contract, event_name, from_block):
    event = getattr(contract.events, event_name)
    latest_block = w3.eth.block_number
    step = 5000
    print(f"🔄 Fetching {event_name} events from block {from_block} to {latest_block}...")
    for start in range(from_block, latest_block + 1, step):
        end = min(start + step - 1, latest_block)
        try:
            event_filter = event.create_filter(fromBlock=start, toBlock=end)
            past_events = event_filter.get_all_entries()
            for e in past_events:
                json_manager.append_blockchain_event({
                    "action": event_name,
                    "contract": contract_address,
                    "tx_hash": e.transactionHash.hex(),
                    "block_number": e.blockNumber,
                    "args": dict(e.args)
                })
            print(f"✅ Synced blocks {start}-{end}, {len(past_events)} events found.")
        except Exception as ex:
            print(f"⚠️ Error fetching blocks {start}-{end}: {ex}")

# Only sync Transfer events for now
sync_past_events(ScaffoldCoin, "Transfer", deployment_block)
