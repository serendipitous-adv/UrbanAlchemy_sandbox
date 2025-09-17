import os
import json
from web3 import Web3
from dotenv import load_dotenv

# ---------------------------
# LOAD ENVIRONMENT VARIABLES
# ---------------------------
load_dotenv()
POLYGON_RPC_URL = os.getenv("POLYGON_RPC_URL")
if not POLYGON_RPC_URL:
    print("❌ POLYGON_RPC_URL not set in environment or .env file. Exiting.")
    exit(1)

# ---------------------------
# CONNECT TO POLYGON
# ---------------------------
w3 = Web3(Web3.HTTPProvider(POLYGON_RPC_URL))
if not w3.is_connected():
    print("❌ Web3 provider not connected. Check your RPC URL. Exiting.")
    exit(1)
else:
    print("✅ Connected to Polygon RPC")

# ---------------------------
# PATH SETUP
# ---------------------------
BASE_DIR = os.path.dirname(__file__)
PER_CONTRACT_DIR = os.path.join(BASE_DIR, "per_contract")
DEPLOYMENT_RECORD_PATH = os.path.join(BASE_DIR, "deployment_record.json")

# ---------------------------
# LOAD MASTER DEPLOYMENT RECORD
# ---------------------------
if not os.path.exists(DEPLOYMENT_RECORD_PATH):
    print(f"❌ Master deployment record not found at {DEPLOYMENT_RECORD_PATH}. Exiting.")
    exit(1)

with open(DEPLOYMENT_RECORD_PATH) as f:
    deployment_record = json.load(f)

print(f"✅ Loaded master deployment record with keys: {list(deployment_record.keys())}")

# ---------------------------
# AUTO-SCAN PER-CONTRACT FILES
# ---------------------------
contracts = {}
if not os.path.exists(PER_CONTRACT_DIR):
    print(f"❌ Per-contract folder not found at {PER_CONTRACT_DIR}. Exiting.")
    exit(1)

for filename in os.listdir(PER_CONTRACT_DIR):
    if filename.endswith("_deployment.json"):
        path = os.path.join(PER_CONTRACT_DIR, filename)
        with open(path) as f:
            contract_name = filename.replace("_deployment.json", "")
            contracts[contract_name] = json.load(f)

print(f"✅ Loaded contracts: {list(contracts.keys())}")

# ---------------------------
# VERIFICATION LOGIC
# ---------------------------
SIGNATURE_SLICES = 3  # start, middle, end
SLICE_LEN_BYTES = 10  # bytes per slice


def verify_contract(contract_name, contract_data):
    """Verifies deployed contract by address, ABI, and multi-slice runtime signature check."""
    print(f"\nVerifying contract: {contract_name}")

    address = contract_data.get("address")
    abi = contract_data.get("abi")
    local_bytecode = contract_data.get("bytecode")

    if not address or not abi:
        print(f"❌ Missing fields in {contract_name}, skipping.")
        return

    try:
        checksum_address = Web3.to_checksum_address(address)
        contract = w3.eth.contract(address=checksum_address, abi=abi)
        onchain_bytecode = w3.eth.get_code(checksum_address).hex()
        if onchain_bytecode.startswith("0x"):
            onchain_bytecode = onchain_bytecode[2:]

        # Multi-slice signature check
        signature_matches = True

        if local_bytecode:
            local_len = len(local_bytecode)
            onchain_len = len(onchain_bytecode)

            for i, pos in enumerate([0, local_len // 2, local_len - SLICE_LEN_BYTES * 2]):
                local_sig = local_bytecode[pos:pos + SLICE_LEN_BYTES * 2].lower()
                onchain_pos = min(pos, onchain_len - SLICE_LEN_BYTES * 2)
                onchain_sig = onchain_bytecode[onchain_pos:onchain_pos + SLICE_LEN_BYTES * 2].lower()

                if local_sig != onchain_sig:
                    signature_matches = False
                    print(f"⚠️ Slice {i + 1} mismatch at byte offset ~{pos // 2}")

            if signature_matches:
                print(f"✅ Multi-slice signature matches for {contract_name}")
            else:
                print(f"⚠️ Some slices mismatch — verify deployment manually")
        else:
            print(f"⚠️ No local bytecode to compare signature for {contract_name}")

        # Optional: sanity check ABI functions
        functions = [func.fn_name for func in contract.all_functions()]
        print(f"ℹ️ ABI functions on-chain: {functions}")

    except Exception as e:
        print(f"❌ Error verifying {contract_name}: {e}")


# ---------------------------
# RUN VERIFICATION FOR ALL CONTRACTS
# ---------------------------
for name, data in contracts.items():
    verify_contract(name, data)

# ---------------------------
# OPTIONAL: Auto-update master deployment record
# ---------------------------
# Uncomment to update master deployment record automatically
# for name, data in contracts.items():
#     deployment_record[name] = data
# with open(DEPLOYMENT_RECORD_PATH, "w") as f:
#     json.dump(deployment_record, f, indent=2)
# print("✅ Master deployment record updated")

print("\n✅ Deployment verification script executed successfully")
