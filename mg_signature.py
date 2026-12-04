"""ECDSA signatures for MG-CHAIN local educational tests only."""

import hashlib
import json

from mg_config import load_config

from ecdsa import (
    SigningKey,
    VerifyingKey,
    SECP256k1,
    BadSignatureError,
)

CHAIN_ID = load_config()["network"]["chainId"]
MAX_MEMO_LENGTH = 280


def canonical(data):
    return json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def address_from_public_key(public_key_hex):
    public_key = bytes.fromhex(public_key_hex)

    if len(public_key) != 64:
        raise ValueError("Invalid public key length")

    return "MG" + hashlib.sha256(public_key).hexdigest()[:40]


def transaction_payload(tx):
    fields = {
        "chain_id": tx["chain_id"],
        "sender": tx["sender"],
        "recipient": tx["recipient"],
        "amount_units": tx["amount_units"],
        "nonce": tx["nonce"],
        "memo": tx.get("memo", ""),
    }
    return canonical(fields)


def create_signed_transaction(
    signing_key,
    recipient,
    amount_units,
    nonce,
    memo="",
):
    if type(amount_units) is not int or amount_units <= 0:
        raise ValueError("Invalid amount")

    if type(nonce) is not int or nonce < 0:
        raise ValueError("Invalid nonce")

    if not isinstance(recipient, str) or not recipient.strip():
        raise ValueError("Invalid recipient")

    if not isinstance(memo, str) or len(memo) > MAX_MEMO_LENGTH:
        raise ValueError("Invalid memo")

    public_key_hex = signing_key.verifying_key.to_string().hex()

    tx = {
        "chain_id": CHAIN_ID,
        "sender": address_from_public_key(public_key_hex),
        "recipient": recipient,
        "amount_units": amount_units,
        "nonce": nonce,
        "memo": memo,
        "public_key": public_key_hex,
    }

    signature = signing_key.sign_deterministic(
        transaction_payload(tx),
        hashfunc=hashlib.sha256,
    )

    tx["signature"] = signature.hex()
    return tx


def verify_transaction(tx):
    if not isinstance(tx, dict):
        return False, "Transaction must be an object"

    required = (
        "chain_id",
        "sender",
        "recipient",
        "amount_units",
        "nonce",
        "public_key",
        "signature",
    )

    if any(key not in tx for key in required):
        return False, "Missing required field"

    if type(tx["chain_id"]) is not int or tx["chain_id"] != CHAIN_ID:
        return False, "Wrong chain ID"

    if not isinstance(tx["sender"], str) or not tx["sender"].strip():
        return False, "Invalid sender"

    if not isinstance(tx["recipient"], str) or not tx["recipient"].strip():
        return False, "Invalid recipient"

    if type(tx["amount_units"]) is not int or tx["amount_units"] <= 0:
        return False, "Invalid amount"

    if type(tx["nonce"]) is not int or tx["nonce"] < 0:
        return False, "Invalid nonce"

    if not isinstance(tx.get("memo", ""), str):
        return False, "Invalid memo"

    if len(tx.get("memo", "")) > MAX_MEMO_LENGTH:
        return False, "Invalid memo"

    if not isinstance(tx["public_key"], str):
        return False, "Invalid public key type"

    if not isinstance(tx["signature"], str):
        return False, "Invalid signature type"

    try:
        public_key_bytes = bytes.fromhex(tx["public_key"])
        signature = bytes.fromhex(tx["signature"])

        if len(public_key_bytes) != 64 or len(signature) != 64:
            return False, "Invalid key or signature length"

        expected_sender = address_from_public_key(tx["public_key"])

        if tx["sender"] != expected_sender:
            return False, "Public key does not match sender"

        public_key = VerifyingKey.from_string(
            public_key_bytes,
            curve=SECP256k1,
        )

        public_key.verify(
            signature,
            transaction_payload(tx),
            hashfunc=hashlib.sha256,
        )

        return True, "Signature valid"

    except (ValueError, BadSignatureError, TypeError, KeyError):
        return False, "Signature verification failed"
