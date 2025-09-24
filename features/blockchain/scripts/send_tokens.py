# features/blockchain/scripts/send_tokens.py
"""
Safe blockchain transfer helper.
All initialization is done inside functions to allow test imports.
"""

from web3 import Web3
from pathlib import Path
import json
import os
from features.blockchain.logging_auditing.blockchain_logger import BlockchainLogger

logger = BlockchainLogger()


async def send_tokens(wallet_address: str, amount: float) -> str:
    """
    Send `amount` of ScaffoldCoin to `wallet_address`.
    Returns transaction hash. Raises RuntimeError on failure.
    """
    try:
        # ----------------------------
        # Load environment & connect
        # ----------------------------
        WEB3_PROVIDER_URI = os.getenv("WEB3_PROVIDER_URI")
        if not WEB3_PROVIDER_URI:
            raise RuntimeError("WEB3_PROVIDER_URI not set in environment")

        w3 = Web3(Web3.HTTPProvider(WEB3_PROVIDER_URI))
        if not w3.is_connected():
            raise RuntimeError(f"Could not connect to blockchain at {WEB3_PROVIDER_URI}")

        # ----------------------------
        # Load contract ABI & deployment
        # ----------------------------
        PROJECT_ROOT = Path(__file__).resolve().parents[3]
        ARTIFACTS_DIR = PROJECT_ROOT / "features" / "blockchain" / "compilation_artifacts"
        DEPLOYMENT_RECORD = ARTIFACTS_DIR / "deployment_record.json"

        with open(ARTIFACTS_DIR / "ScaffoldCoin.json", "r") as f:
            compiled = json.load(f)

        SCAFFOLDCOIN_ABI = compiled["contracts"]["ScaffoldCoin.sol"]["ScaffoldCoin"]["abi"]

        with open(DEPLOYMENT_RECORD, "r") as f:
            deployment = json.load(f)
        SCAFFOLDCOIN_ADDRESS = deployment["ScaffoldCoin"]["address"]

        contract = w3.eth.contract(address=SCAFFOLDCOIN_ADDRESS, abi=SCAFFOLDCOIN_ABI)

        # ----------------------------
        # Build, sign, and send transaction
        # ----------------------------
        tx = contract.functions.transfer(wallet_address, int(amount * 10**18)).build_transaction({
            'from': w3.eth.default_account,
            'nonce': w3.eth.get_transaction_count(w3.eth.default_account),
            'gas': 200000,
            'gasPrice': w3.eth.gas_price,
        })

        signed_tx = w3.eth.account.sign_transaction(tx, private_key=os.getenv("PRIVATE_KEY"))
        tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

        logger.log_event(
            event_type="Transfer",
            contract="ScaffoldCoin",
            tx_hash=tx_hash.hex(),
            details={"to": wallet_address, "value": amount},
        )

        return tx_hash.hex()

    except Exception as e:
        logger.log_event(
            event_type="TransferFailed",
            contract="ScaffoldCoin",
            tx_hash=None,
            details={"to": wallet_address, "value": amount, "error": str(e)},
        )
        raise RuntimeError(f"Blockchain transfer failed: {e}")
