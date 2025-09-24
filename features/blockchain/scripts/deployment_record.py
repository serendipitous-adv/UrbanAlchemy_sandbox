import os
import json
from features.blockchain.logging_auditing.blockchain_logger import blockchain_logger as logger

# ----------------------------
# Determine project root
# ----------------------------
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# ----------------------------
# Auto-find compiled contract JSON
# ----------------------------
def find_contract_json(filename="ScaffoldCoin.json", search_root=PROJECT_ROOT):
    for root, dirs, files in os.walk(search_root):
        if filename in files:
            return os.path.join(root, filename)
    return None

scaffold_file = find_contract_json()
if not scaffold_file:
    raise FileNotFoundError("❌ Could not find ScaffoldCoin.json in project tree.")

print(f"✅ Found compiled contract at: {scaffold_file}")

# ----------------------------
# Load compiled JSON
# ----------------------------
with open(scaffold_file, "r", encoding="utf-8") as f:
    compiled = json.load(f)

contract_data = compiled.get("contracts", {}).get("ScaffoldCoin.sol", {}).get("ScaffoldCoin")
if not contract_data:
    raise KeyError("❌ Could not find 'ScaffoldCoin' contract inside compiled JSON.")

abi = contract_data["abi"]
bytecode = contract_data["evm"]["bytecode"]["object"]

# ----------------------------
# Save deployment record
# ----------------------------
deployment_dir = os.path.join(PROJECT_ROOT, "deployment_records")
os.makedirs(deployment_dir, exist_ok=True)

# Replace with your deployed address
deployed_address = "0x14285bcBf615Ea92546b8fE6bA0Da46273a67327"

record = {
    "address": deployed_address,
    "abi": abi,
    "bytecode": bytecode
}

record_file = os.path.join(deployment_dir, "ScaffoldCoin_deployment.json")
with open(record_file, "w", encoding="utf-8") as f:
    json.dump(record, f, indent=4)

print(f"✅ Deployment record saved at {record_file}")
