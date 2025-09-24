"""
Blockchain Logger
-----------------
Centralized helper for logging blockchain events (deployments, transfers, mints, etc.)
to persistent JSON files. Preserves ABI, bytecode, deployed addresses, and additional
metadata with timestamps.

Usage:
    from features.blockchain.logging_auditing.blockchain_logger import BlockchainLogger

    logger = BlockchainLogger()
    logger.log_deployment(
        contract_name="ScaffoldCoin",
        source_file="ScaffoldCoin.sol",
        deployed_address="0x14285bcBf615Ea92546b8fE6bA0Da46273a67327",
        compiled_json_path="path/to/ScaffoldCoin.json"
    )

    logger.log_event(
        event_type="transfer",
        contract="ScaffoldCoin",
        tx_hash="0x123...",
        initiator="0xabc...",
        details={"from": "0xabc", "to": "0xdef", "amount": 1000}
    )
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Dict, Any

# ----------------------------
# Determine project root
# ----------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

class BlockchainLogger:
    """Centralized logger for blockchain-related events."""

    def __init__(self, deployment_record_file: Optional[str] = None):
        """
        Initialize the logger.

        Args:
            deployment_record_file (Optional[str]): Full path to the JSON file
                where all deployments are stored.
                Defaults to PROJECT_ROOT / "compilation_artifacts/deployment_record.json".
        """
        self.deployment_record_file = Path(deployment_record_file) if deployment_record_file else \
            PROJECT_ROOT / "compilation_artifacts" / "deployment_record.json"
        self.deployment_record_file.parent.mkdir(parents=True, exist_ok=True)

    # ----------------------------
    # Deployment logging
    # ----------------------------
    def log_deployment(
        self,
        contract_name: str,
        source_file: Optional[str],
        deployed_address: str,
        compiled_json_path: Optional[str] = None,
    ) -> str:
        """
        Log or update a contract deployment in a centralized JSON file.

        Args:
            contract_name (str): Name of the contract.
            source_file (Optional[str]): Name of the source file.
            deployed_address (str): Deployed contract address.
            compiled_json_path (Optional[str]): Path to compiled JSON to extract ABI/bytecode.

        Returns:
            str: Path to the deployment record JSON.
        """
        abi, bytecode = None, None
        compiled_path_str = None

        if compiled_json_path:
            compiled_path = Path(compiled_json_path)
            compiled_path_str = str(compiled_path)
            if not compiled_path.exists():
                raise FileNotFoundError(f"❌ Could not find compiled JSON at {compiled_json_path}")

            with compiled_path.open("r", encoding="utf-8") as f:
                compiled = json.load(f)

            contract_data = compiled.get("contracts", {}).get(source_file, {}).get(contract_name)
            if not contract_data:
                raise KeyError(f"❌ Could not find '{contract_name}' contract inside compiled JSON.")

            abi = contract_data.get("abi")
            bytecode = contract_data.get("evm", {}).get("bytecode", {}).get("object")

        # Load existing records
        if self.deployment_record_file.exists():
            with self.deployment_record_file.open("r", encoding="utf-8") as f:
                all_records = json.load(f)
        else:
            all_records = {}

        # Merge/update record
        record = all_records.get(contract_name, {})
        record.update({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "address": deployed_address,
            "abi": abi if abi is not None else record.get("abi", []),
            "bytecode": bytecode if bytecode else record.get("bytecode"),
            "source_file": source_file if source_file else record.get("source_file"),
            "compiled_json_path": compiled_path_str if compiled_path_str else record.get("compiled_json_path")
        })

        all_records[contract_name] = record

        # Write back to deployment_record.json
        with self.deployment_record_file.open("w", encoding="utf-8") as f:
            json.dump(all_records, f, indent=4)

        print(f"✅ Deployment record updated at {self.deployment_record_file}")
        return str(self.deployment_record_file)

    # ----------------------------
    # Generic blockchain event logging
    # ----------------------------
    def log_event(
        self,
        event_type: str,
        contract: str,
        tx_hash: str,
        initiator: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Log a generic blockchain event (transfer, mint, state change, etc.).

        Args:
            event_type (str): Type of event (e.g., "transfer", "mint").
            contract (str): Contract name.
            tx_hash (str): Transaction hash.
            initiator (Optional[str]): Address initiating the action.
            details (Optional[Dict[str, Any]]): Extra data (amounts, recipients, notes).

        Returns:
            str: Path to the saved JSON log.
        """
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "contract": contract,
            "tx_hash": tx_hash,
            "initiator": initiator,
            "details": details or {}
        }

        # Event-specific filename
        # Safely handle None tx_hash
        short_hash = tx_hash[:8] if tx_hash else "NOHASH"
        event_file = self.deployment_record_file.parent / f"{contract}_{event_type}_{short_hash}.json"

        with event_file.open("w", encoding="utf-8") as f:
            json.dump(record, f, indent=4)

        print(f"✅ Blockchain event logged at {event_file}")
        return str(event_file)

# Singleton instance
blockchain_logger = BlockchainLogger()
