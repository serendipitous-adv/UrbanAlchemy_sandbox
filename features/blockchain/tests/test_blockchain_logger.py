# features/blockchain/tests/test_blockchain_logger.py

import sys
from pathlib import Path
import json
import shutil
import pytest
from datetime import datetime, timezone

# ----------------------------
# Ensure project root is on sys.path
# ----------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[3]  # UrbanAlchemy_sandbox
sys.path.insert(0, str(PROJECT_ROOT))

from features.blockchain.logging_auditing.blockchain_logger import BlockchainLogger

# ----------------------------
# Paths
# ----------------------------
ARTIFACTS_DIR = PROJECT_ROOT / "features" / "blockchain" / "compilation_artifacts"
DEPLOYMENT_RECORD = ARTIFACTS_DIR / "deployment_record.json"

# ----------------------------
# Fixtures
# ----------------------------
@pytest.fixture
def logger():
    return BlockchainLogger(deployment_record_file=DEPLOYMENT_RECORD)

@pytest.fixture
def reset_deployment_record():
    # Backup existing file if it exists
    backup_path = DEPLOYMENT_RECORD.with_suffix(".bak")
    if DEPLOYMENT_RECORD.exists():
        shutil.copy(DEPLOYMENT_RECORD, backup_path)
    yield
    # Restore backup after test
    if backup_path.exists():
        shutil.move(backup_path, DEPLOYMENT_RECORD)

# ----------------------------
# Tests
# ----------------------------

def test_log_deployment_creates_record(logger, reset_deployment_record):
    dummy_compiled = {
        "contracts": {
            "ScaffoldCoin.sol": {
                "ScaffoldCoin": {
                    "abi": [{"dummy": "abi"}],
                    "evm": {"bytecode": {"object": "0xdeadbeef"}}
                }
            }
        }
    }

    compiled_json_path = ARTIFACTS_DIR / "dummy_scaffoldcoin.json"
    with compiled_json_path.open("w", encoding="utf-8") as f:
        json.dump(dummy_compiled, f)

    logger.log_deployment(
        contract_name="ScaffoldCoin",
        source_file="ScaffoldCoin.sol",
        deployed_address="0x14285bcBf615Ea92546b8fE6bA0Da46273a67327",
        compiled_json_path=str(compiled_json_path)
    )

    # Verify deployment_record.json
    with DEPLOYMENT_RECORD.open("r", encoding="utf-8") as f:
        data = json.load(f)

    assert "ScaffoldCoin" in data
    assert data["ScaffoldCoin"]["address"] == "0x14285bcBf615Ea92546b8fE6bA0Da46273a67327"
    assert data["ScaffoldCoin"]["abi"] == [{"dummy": "abi"}]

    # Cleanup dummy compiled file
    compiled_json_path.unlink()

def test_log_event_positional_args(logger, reset_deployment_record):
    # Single Transfer event
    logger.log_event(
        "Transfer",  # event_type
        "ScaffoldCoin",  # contract
        "0xEV123",  # tx_hash
        details={"from": "0xFROM", "to": "0xTO", "value": 500}
    )

def test_log_multiple_events(logger, reset_deployment_record):
    events_data = [
        {"tx_hash": "0xEV001", "value": 100},
        {"tx_hash": "0xEV002", "value": 200},
        {"tx_hash": "0xEV003", "value": 300},
    ]

    for e in events_data:
        logger.log_event(
            "Transfer",
            "ScaffoldCoin",
            e["tx_hash"],
            details={"from": "0xFROM", "to": "0xTO", "value": e["value"]}
        )
def test_log_failed_transaction_event(logger, reset_deployment_record):
    """Ensure TransferFailed events are logged with correct error info."""
    error_msg = "Insufficient funds"
    wallet_address = "0xFAKEUSER"
    amount = 42

    logger.log_event(
        event_type="TransferFailed",
        contract="ScaffoldCoin",
        tx_hash=None,
        details={"to": wallet_address, "value": amount, "error": error_msg}
    )

    # Verify the last logged event
    last_event = logger.events[-1]
    assert last_event["event_type"] == "TransferFailed"
    assert last_event["contract"] == "ScaffoldCoin"
    assert last_event["tx_hash"] is None
    assert last_event["details"]["to"] == wallet_address
    assert last_event["details"]["value"] == amount
    assert last_event["details"]["error"] == error_msg
