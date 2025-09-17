import os
import json
from dotenv import load_dotenv
from web3 import Web3

# -----------------------------
# Paths and Environment
# -----------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
BUILD_DIR = os.path.join(SCRIPT_DIR, "build")
COMPILED_JSON = os.path.join(PROJECT_ROOT, "compiled_sol.json")

DOTENV_PATH = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(DOTENV_PATH):
    load_dotenv(DOTENV_PATH)
    print(f"✅ Loaded .env from {DOTENV_PATH}")
else:
    print(f"⚠️ .env file not found at {DOTENV_PATH}")

POLYGON_RPC_URL = os.environ.get("POLYGON_RPC_URL")
CHAIN_ID = int(os.environ.get("CHAIN_ID", 80002))

# -----------------------------
# Print paths
# -----------------------------
print(f"SCRIPT_DIR: {SCRIPT_DIR}")
print(f"PROJECT_ROOT: {PROJECT_ROOT}")
print(f"BUILD_DIR: {BUILD_DIR}")
print(f"COMPILED_JSON: {COMPILED_JSON}")
print(f"POLYGON_RPC_URL: {POLYGON_RPC_URL}")

# -----------------------------
# Connect to network
# -----------------------------
if not POLYGON_RPC_URL:
    raise Exception("❌ POLYGON_RPC_URL not set in environment")

w3 = Web3(Web3.HTTPProvider(POLYGON_RPC_URL))
if not w3.is_connected():
    raise Exception(f"❌ Cannot connect to network at {POLYGON_RPC_URL}")

print(f"✅ Connected to network, chain ID: {CHAIN_ID}")

# -----------------------------
# Load compiled JSON
# -----------------------------
if os.path.exists(COMPILED_JSON):
    with open(COMPILED_JSON, "r", encoding="utf-8") as f:
        compiled_sol = json.load(f)
    print(f"✅ Loaded compiled JSON from {COMPILED_JSON}")
else:
    print(f"⚠️ Compiled JSON not found at {COMPILED_JSON}, skipping load")
    compiled_sol = None
