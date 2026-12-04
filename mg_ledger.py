"""Deterministic balance ledger for the MG-CHAIN local prototype."""

from collections import defaultdict


class LedgerError(ValueError):
    pass


def calculate_balances(blocks):
    balances = defaultdict(int)
    seen_transactions = set()

    if not isinstance(blocks, list):
        raise LedgerError("Blocks must be a list")

    for block in blocks:
        if not isinstance(block, dict):
            raise LedgerError("Invalid block")

        transactions = block.get("transactions", [])
        if not isinstance(transactions, list):
            raise LedgerError("Invalid transactions list")

        for tx in transactions:
            if not isinstance(tx, dict):
                raise LedgerError("Invalid transaction")

            # Unsigned local tests are never spendable transfers.
            if tx.get("status") != "SIGNED":
                continue

            tx_id = tx.get("tx_id")
            sender = tx.get("sender")
            recipient = tx.get("recipient")
            amount = tx.get("amount_units")

            if not isinstance(tx_id, str) or not tx_id.strip():
                raise LedgerError("Missing transaction ID")

            if tx_id in seen_transactions:
                raise LedgerError("Duplicate transaction ID")

            if not isinstance(sender, str) or not sender.strip():
                raise LedgerError("Invalid sender")

            if not isinstance(recipient, str) or not recipient.strip():
                raise LedgerError("Invalid recipient")

            if sender == recipient:
                raise LedgerError("Sender and recipient must differ")

            if type(amount) is not int or amount <= 0:
                raise LedgerError("Amount must be a positive integer")

            if balances[sender] < amount:
                raise LedgerError("Insufficient balance")

            seen_transactions.add(tx_id)
            balances[sender] -= amount
            balances[recipient] += amount

    return dict(balances)


def get_balance(blocks, address):
    if not isinstance(address, str) or not address.strip():
        raise LedgerError("Invalid address")

    return calculate_balances(blocks).get(address, 0)
