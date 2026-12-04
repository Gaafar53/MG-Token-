"""Read-only integration checks for the MG-CHAIN local prototype."""

from mg_chain_v2_engine import validate_chain
from mg_config import load_config
from mg_signature import verify_transaction
from mg_signed_ledger import (
    calculate_signed_balances,
    transaction_id,
    SignedLedgerError,
)


class IntegrationError(ValueError):
    pass




def validate_chain_integrity(data):
    try:
        validate_chain(data)
    except ValueError as exc:
        raise IntegrationError(str(exc)) from exc

    config = load_config()
    expected = config["network"]

    return {
        "valid": True,
        "network": expected["name"],
        "chain_id": expected["chainId"],
        "genesis_hash": expected["genesisHash"],
        "blocks": len(data["blocks"]),
        "mode": "local_prototype",
    }


def calculate_chain_balances(data, initial_balances=None):
    validate_chain_integrity(data)

    blocks = data["blocks"]

    for block_index, block in enumerate(blocks):
        for tx in block["transactions"]:
            if not isinstance(tx, dict):
                raise IntegrationError("Invalid transaction object")

            if tx.get("status") != "SIGNED":
                raise IntegrationError(
                    f"Unsigned or unsupported transaction in block {block_index}"
                )

            valid, reason = verify_transaction(tx)
            if not valid:
                raise IntegrationError(reason)

            if tx.get("tx_id") != transaction_id(tx):
                raise IntegrationError("Invalid transaction ID")

    try:
        balances = calculate_signed_balances(
            blocks,
            initial_balances=initial_balances,
        )
    except SignedLedgerError as exc:
        raise IntegrationError(str(exc)) from exc

    return balances
