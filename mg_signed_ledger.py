"""Experimental signed ledger for MG-CHAIN local tests only."""

import hashlib
import json

from collections import defaultdict
from mg_signature import verify_transaction


class SignedLedgerError(ValueError):
    pass


def transaction_id(tx):
    data = {
        key: value
        for key, value in tx.items()
        if key != "tx_id"
    }
    encoded = json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return hashlib.sha256(encoded).hexdigest()


def calculate_signed_balances(blocks, initial_balances=None):
    if not isinstance(blocks, list):
        raise SignedLedgerError("Blocks must be a list")

    balances = defaultdict(int)
    nonces = defaultdict(int)
    seen_ids = set()

    if initial_balances is not None:
        if not isinstance(initial_balances, dict):
            raise SignedLedgerError("Invalid initial balances")

        for address, amount in initial_balances.items():
            if not isinstance(address, str) or not address:
                raise SignedLedgerError("Invalid initial address")
            if type(amount) is not int or amount < 0:
                raise SignedLedgerError("Invalid initial amount")
            balances[address] = amount

    for block in blocks:
        if not isinstance(block, dict):
            raise SignedLedgerError("Invalid block")

        transactions = block.get("transactions", [])
        if not isinstance(transactions, list):
            raise SignedLedgerError("Invalid transactions list")

        for tx in transactions:
            if not isinstance(tx, dict):
                raise SignedLedgerError("Invalid transaction")

            status = tx.get("status")

            if status == "UNSIGNED_LOCAL_TEST":
                continue

            if status != "SIGNED":
                raise SignedLedgerError("Unsupported transaction status")

            valid, reason = verify_transaction(tx)
            if not valid:
                raise SignedLedgerError(reason)

            tx_id = tx.get("tx_id")
            if not isinstance(tx_id, str) or tx_id != transaction_id(tx):
                raise SignedLedgerError("Invalid transaction ID")

            if tx_id in seen_ids:
                raise SignedLedgerError("Duplicate transaction ID")

            sender = tx["sender"]
            recipient = tx["recipient"]
            amount = tx["amount_units"]
            nonce = tx["nonce"]

            if nonce != nonces[sender]:
                raise SignedLedgerError("Invalid transaction nonce")

            if balances[sender] < amount:
                raise SignedLedgerError("Insufficient balance")

            seen_ids.add(tx_id)
            nonces[sender] += 1
            balances[sender] -= amount
            balances[recipient] += amount

    return dict(balances)
