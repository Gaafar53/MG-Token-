import argparse
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path
from mg_tx_rules import validate_transaction
from mg_config import load_config
from datetime import datetime, timezone

CHAIN_FILE = Path("mg_chain_v2.json")
BACKUP_FILE = Path("mg_chain_v2.pre_engine.backup.json")
ZERO_HASH = "0" * 64


def canonical_json(data):
    return json.dumps(
        data,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    ).encode("utf-8")


def calculate_hash(block):
    data = {k: v for k, v in block.items() if k != "hash"}
    return hashlib.sha256(canonical_json(data)).hexdigest()


def load_chain():
    if not CHAIN_FILE.exists():
        raise ValueError("mg_chain_v2.json not found")

    with CHAIN_FILE.open(encoding="utf-8") as f:
        return json.load(f)


def validate_chain(data):
    if not isinstance(data, dict):
        raise ValueError("Chain data must be an object")

    if data.get("status") != "local_prototype":
        raise ValueError("Invalid chain status: local_prototype required")

    config = load_config()
    expected_network = config["network"]
    expected_currency = config["nativeCurrency"]
    network = data.get("network")

    if not isinstance(network, dict):
        raise ValueError("Missing network identity")

    if network.get("name") != expected_network["name"]:
        raise ValueError("Wrong network name")

    if type(network.get("chainId")) is not int:
        raise ValueError("Invalid chain ID")

    if network.get("chainId") != expected_network["chainId"]:
        raise ValueError("Wrong chain ID")

    if network.get("currency") != expected_currency["symbol"]:
        raise ValueError("Wrong currency symbol")

    if type(network.get("decimals")) is not int:
        raise ValueError("Invalid currency decimals")

    if network.get("decimals") != expected_currency["decimals"]:
        raise ValueError("Wrong currency decimals")

    blocks = data.get("blocks")

    if not isinstance(blocks, list):
        raise ValueError("Blocks must be a list")

    if not blocks:
        raise ValueError("Chain must contain a genesis block")

    for i, block in enumerate(blocks):
        if not isinstance(block, dict):
            raise ValueError(f"Invalid block object: {i}")

        if type(block.get("index")) is not int:
            raise ValueError(f"Invalid block index: {i}")

        if block["index"] != i:
            raise ValueError(f"Invalid block index: {i}")

        timestamp = block.get("timestamp")
        if not isinstance(timestamp, str):
            raise ValueError(f"Invalid timestamp at block {i}")

        try:
            parsed_timestamp = datetime.fromisoformat(timestamp)
        except ValueError:
            raise ValueError(f"Invalid timestamp at block {i}")

        if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() is None:
            raise ValueError(f"Timestamp timezone required at block {i}")

        if i > 0:
            previous_timestamp = datetime.fromisoformat(
                blocks[i - 1]["timestamp"]
            )
            if parsed_timestamp <= previous_timestamp:
                raise ValueError(
                    f"Block timestamp precedes previous block at index {i}"
                )

        expected_type = (
            "MG_V2_GENESIS" if i == 0 else "LOCAL_TEST_BLOCK"
        )
        if block.get("type") != expected_type:
            raise ValueError(f"Unsupported block type at index {i}")

        expected_previous = ZERO_HASH if i == 0 else blocks[i - 1]["hash"]

        if block.get("prev_hash") != expected_previous:
            raise ValueError(f"Broken link at block {i}")

        if block.get("hash") != calculate_hash(block):
            raise ValueError(f"Invalid hash at block {i}")

        if i == 0:
            if block.get("hash") != expected_network["genesisHash"]:
                raise ValueError("Genesis does not match canonical config")
            if block.get("transactions") != []:
                raise ValueError("Genesis transactions are not supported")

        transactions = block.get("transactions", [])
        if not isinstance(transactions, list):
            raise ValueError(f"Invalid transactions in block {i}")

        for tx in transactions:
            if not isinstance(tx, dict):
                raise ValueError(f"Invalid transaction object in block {i}")

            errors = validate_transaction({
                "from": tx.get("sender"),
                "to": tx.get("recipient"),
                "amount_units": tx.get("amount_units"),
                "memo": tx.get("memo", "")
            })
            if errors:
                raise ValueError(f"Invalid transaction in block {i}: " + "; ".join(errors))

            if tx.get("status") != "UNSIGNED_LOCAL_TEST":
                raise ValueError(f"Unexpected transaction status in block {i}")

    return True


def save_chain(data):
    validate_chain(data)

    if not BACKUP_FILE.exists():
        shutil.copy2(CHAIN_FILE, BACKUP_FILE)

    fd, temp_name = tempfile.mkstemp(
        prefix="mg_chain_v2_",
        suffix=".tmp",
        dir="."
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())

        os.replace(temp_name, CHAIN_FILE)
    finally:
        if os.path.exists(temp_name):
            os.remove(temp_name)


def initialize():
    data = load_chain()

    if data["blocks"]:
        print("V2 already initialized.")
        return

    genesis = {
        "index": 0,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "type": "MG_V2_GENESIS",
        "transactions": [],
        "prev_hash": ZERO_HASH
    }

    genesis["hash"] = calculate_hash(genesis)
    data["blocks"].append(genesis)
    data["status"] = "local_prototype"
    save_chain(data)

    print("MG-CHAIN V2 genesis created.")
    print("Genesis hash:", genesis["hash"])


def add_transaction(sender, recipient, amount_units, memo):
    errors = validate_transaction({
        "from": sender,
        "to": recipient,
        "amount_units": amount_units,
        "memo": memo
    })
    if errors:
        raise ValueError("; ".join(errors))

    data = load_chain()

    if not data["blocks"]:
        raise ValueError("Run init before adding transactions")

    validate_chain(data)

    transaction = {
        "sender": sender,
        "recipient": recipient,
        "amount_units": amount_units,
        "status": "UNSIGNED_LOCAL_TEST"
    }

    if memo:
        transaction["memo"] = memo

    previous = data["blocks"][-1]

    block = {
        "index": len(data["blocks"]),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "type": "LOCAL_TEST_BLOCK",
        "transactions": [transaction],
        "prev_hash": previous["hash"]
    }

    block["hash"] = calculate_hash(block)
    data["blocks"].append(block)
    save_chain(data)

    print("Local test block added.")
    print("Block:", block["index"])
    print("Hash:", block["hash"])
    print("Transaction status: UNSIGNED LOCAL TEST")


def status():
    data = load_chain()
    validate_chain(data)

    print("Network:", data["network"]["name"])
    print("Chain ID:", data["network"]["chainId"])
    print("Currency:", data["network"]["currency"])
    print("Blocks:", len(data["blocks"]))
    print("Archived legacy blocks:", len(data["archivedLegacyBlocks"]))
    print("Integrity: PASS")
    print("Mode:", data["status"])


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init")
    sub.add_parser("status")

    add = sub.add_parser("add")
    add.add_argument("--from", dest="sender", required=True)
    add.add_argument("--to", dest="recipient", required=True)
    add.add_argument("--amount-units", type=int, required=True)
    add.add_argument("--memo", default="")

    args = parser.parse_args()

    if args.command == "init":
        initialize()
    elif args.command == "status":
        status()
    elif args.command == "add":
        add_transaction(
            args.sender,
            args.recipient,
            args.amount_units,
            args.memo
        )


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"ERROR: {error}")
