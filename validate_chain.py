"""Read-only structural validator for the legacy MG chain JSON file.

This tool never writes to or repairs the source chain file.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from mg_config import load_config


def validate_chain(chain: list[dict[str, Any]], expected_genesis_hash: str) -> list[str]:
    issues: list[str] = []
    if not isinstance(chain, list) or not chain:
        return ["ERROR: chain is empty or is not a JSON list"]

    genesis = chain[0]
    if genesis.get("index") != 0:
        issues.append("ERROR: genesis index must be 0")
    if genesis.get("hash") != expected_genesis_hash:
        issues.append("ERROR: genesis hash does not match canonical configuration")
    if genesis.get("prev_hash") != "0" * 64:
        issues.append("ERROR: genesis prev_hash must be 64 zeroes")

    for position, block in enumerate(chain[1:], start=1):
        if block.get("index") != position:
            issues.append(f"ERROR: block at position {position} has index {block.get('index')!r}")
        previous = chain[position - 1]
        if not block.get("prev_hash"):
            issues.append(f"WARNING: block {position} has no prev_hash; legacy record cannot be link-verified")
        elif block["prev_hash"] != previous.get("hash"):
            issues.append(f"ERROR: block {position} prev_hash does not match previous block hash")
        if not block.get("hash"):
            issues.append(f"ERROR: block {position} has no hash")

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate MG chain JSON without modifying it.")
    parser.add_argument("--chain", default="mg_chain.json", help="Path to chain JSON file")
    args = parser.parse_args()

    config = load_config()
    expected_hash = config["network"]["genesisHash"]
    chain_path = Path(args.chain)
    if not chain_path.exists():
        print(f"ERROR: chain file not found: {chain_path}")
        return 2

    try:
        chain = json.loads(chain_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read chain JSON: {exc}")
        return 2

    issues = validate_chain(chain, expected_hash)
    print(f"Network: {config['network']['name']} | Chain ID: {config['network']['chainId']}")
    print(f"Currency: {config['nativeCurrency']['name']} ({config['nativeCurrency']['symbol']})")
    print(f"Blocks inspected: {len(chain) if isinstance(chain, list) else 0}")
    print("Genesis hash status: " + config["network"].get("genesisHashStatus", "unspecified"))
    if not issues:
        print("PASS: structural checks passed")
        return 0

    for issue in issues:
        print(issue)
    return 1 if any(item.startswith("ERROR:") for item in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
