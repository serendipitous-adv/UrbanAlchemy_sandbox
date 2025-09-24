import json
import os
from datetime import datetime
from typing import Any, Dict, List

# Root-level data folder
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
BLOCKCHAIN_LOG_FILE = os.path.join(DATA_DIR, "blockchain_log.json")
# PLAYER_REWARDS_FILE = os.path.join(DATA_DIR, "player_rewards.json")  # Uncomment when integrating rewards


def _init_file(file_path: str):
    """Ensure the given file exists and is valid JSON."""
    if not os.path.exists(file_path):
        with open(file_path, "w") as f:
            json.dump([], f)


def load(file_path: str) -> List[Dict[str, Any]]:
    """Load all records from a JSON file."""
    _init_file(file_path)
    with open(file_path, "r") as f:
        return json.load(f)


def append(file_path: str, entry: Dict[str, Any], timestamp: bool = True) -> None:
    """Append a new entry with optional timestamp to a JSON file."""
    _init_file(file_path)
    records = load(file_path)

    if timestamp:
        entry["timestamp"] = datetime.utcnow().isoformat()

    records.append(entry)

    with open(file_path, "w") as f:
        json.dump(records, f, indent=2)


def clear(file_path: str) -> None:
    """Reset a JSON file (use carefully!)."""
    with open(file_path, "w") as f:
        json.dump([], f)


# =====================
# Blockchain-specific helpers
# =====================

def append_blockchain_event(entry: Dict[str, Any]) -> None:
    """Append a blockchain event to the log."""
    append(BLOCKCHAIN_LOG_FILE, entry)


# =====================
# Rewards integration placeholders (commented for now)
# =====================

# def append_reward(entry: Dict[str, Any]) -> None:
#     """Append a player reward entry to the rewards file."""
#     append(PLAYER_REWARDS_FILE, entry)
