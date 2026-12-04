"""Structural transaction checks for the MG-CHAIN local prototype."""

MAX_ADDRESS_LENGTH = 128
MAX_MEMO_LENGTH = 280

def validate_transaction(tx):
    errors = []

    if not isinstance(tx, dict):
        return ["Transaction must be a JSON object"]

    sender = tx.get("from")
    receiver = tx.get("to")
    amount = tx.get("amount_units")
    memo = tx.get("memo", "")

    if not isinstance(sender, str) or not sender.strip():
        errors.append("Invalid sender")
    elif len(sender) > MAX_ADDRESS_LENGTH:
        errors.append("Sender is too long")

    if not isinstance(receiver, str) or not receiver.strip():
        errors.append("Invalid receiver")
    elif len(receiver) > MAX_ADDRESS_LENGTH:
        errors.append("Receiver is too long")

    if isinstance(amount, bool) or not isinstance(amount, int):
        errors.append("Amount must be an integer")
    elif amount <= 0:
        errors.append("Amount must be greater than zero")

    if not isinstance(memo, str):
        errors.append("Memo must be text")
    elif len(memo) > MAX_MEMO_LENGTH:
        errors.append("Memo is too long")

    if isinstance(sender, str) and isinstance(receiver, str):
        if sender.strip() and receiver.strip():
            if sender.strip() == receiver.strip():
                errors.append("Sender and receiver must differ")

    return errors

def is_valid_transaction(tx):
    return len(validate_transaction(tx)) == 0
