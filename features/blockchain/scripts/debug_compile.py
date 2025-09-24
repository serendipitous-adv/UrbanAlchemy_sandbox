import os
from solcx import compile_standard, install_solc, set_solc_version, get_installed_solc_versions
from features.blockchain.logging_auditing.blockchain_logger import blockchain_logger as logger

# Paths
CONTRACTS_DIR = os.path.join(os.getcwd(), "contracts")
CONTRACT_FILE = "ScaffoldCoin.sol"
SOLC_VERSION = "0.8.24"

# Step 1: Install solc if missing
installed_versions = get_installed_solc_versions()
if SOLC_VERSION not in [str(v) for v in installed_versions]:
    print(f"Installing solc {SOLC_VERSION}...")
    install_solc(SOLC_VERSION)
set_solc_version(SOLC_VERSION)

# Step 2: Check files
contract_path = os.path.join(CONTRACTS_DIR, CONTRACT_FILE)
openzeppelin_dir = os.path.join(CONTRACTS_DIR, "openzeppelin")

print("Contract path:", contract_path)
print("OpenZeppelin path:", openzeppelin_dir)

if os.path.isfile(contract_path):
    print(f"✅ {CONTRACT_FILE} exists")
else:
    print(f"❌ {CONTRACT_FILE} NOT found")

# Step 3: Compile
with open(contract_path) as f:
    source = f.read()

try:
    compiled_sol = compile_standard(
        {
            "language": "Solidity",
            "sources": {CONTRACT_FILE: {"content": source}},
            "settings": {
                "outputSelection": {"*": {"*": ["abi", "metadata", "evm.bytecode", "evm.bytecode.sourceMap"]}},
                "remappings": [f"openzeppelin={openzeppelin_dir}"],
            },
        },
        allow_paths=CONTRACTS_DIR
    )
    print("✅ Contract compiled successfully!")
except Exception as e:
    print("❌ Compilation failed:")
    print(e)
