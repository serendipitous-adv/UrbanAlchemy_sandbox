import json
import os
from solcx import compile_standard, install_solc

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTRACTS_DIR = os.path.join(BASE_DIR, "contracts")
NODE_MODULES_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "..", "node_modules"))
SOL_FILE = os.path.join(CONTRACTS_DIR, "ScaffoldCoin.sol")

# Install solc
SOLC_VERSION = "0.8.30"
install_solc(SOLC_VERSION)

# Read Solidity source
with open(SOL_FILE, "r", encoding="utf-8") as f:
    source_code = f.read()

# Compile with remappings
standard_json_input = {
    "language": "Solidity",
    "sources": {"ScaffoldCoin.sol": {"content": source_code}},
    "settings": {
        "outputSelection": {
            "*": {"*": ["abi", "metadata", "evm.bytecode", "evm.sourceMap"]}
        },
        # This tells solc: when you see @openzeppelin/, look in node_modules/@openzeppelin/
        "remappings": [f"@openzeppelin/={NODE_MODULES_DIR.replace(os.sep, '/')}/@openzeppelin/"]
    }
}

compiled_sol = compile_standard(
    standard_json_input,
    solc_version=SOLC_VERSION,
    allow_paths=[CONTRACTS_DIR, NODE_MODULES_DIR]
)

# Save compiled output
BUILD_DIR = os.path.join(BASE_DIR, "build")
os.makedirs(BUILD_DIR, exist_ok=True)
with open(os.path.join(BUILD_DIR, "ScaffoldCoin.json"), "w", encoding="utf-8") as f:
    json.dump(compiled_sol, f, indent=4)

print("✅ ScaffoldCoin compiled successfully! Output in build/ScaffoldCoin.json")
