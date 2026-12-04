"""Local-only experimental chain sync client.

Fetches and validates a chain without modifying any chain file.
"""

import json
import socket
from pathlib import Path

from mg_chain_v2_engine import validate_chain

HOST = "127.0.0.1"
PORT = 7739
EXPECTED_NETWORK = "MG-CHAIN"
EXPECTED_CHAIN_ID = 7737005


def fetch_chain():
    with socket.create_connection((HOST, PORT), timeout=5) as sock:
        sock.sendall(b'{"action":"get_chain"}\n')
        response = sock.makefile("r").readline(1024 * 1024 + 1)

    if not response or len(response) > 1024 * 1024:
        raise RuntimeError("Invalid or oversized response")

    data = json.loads(response)

    if data.get("ok") is not True:
        raise RuntimeError("Source node rejected the request")

    chain = data.get("chain")

    if not isinstance(chain, dict):
        raise RuntimeError("Missing chain data")

    if chain.get("network", {}).get("name") != EXPECTED_NETWORK:
        raise RuntimeError("Wrong network")

    if chain.get("network", {}).get("chainId") != EXPECTED_CHAIN_ID:
        raise RuntimeError("Wrong chain ID")

    validate_chain(chain)
    return chain


if __name__ == "__main__":
    chain = fetch_chain()

    print("SOURCE NODE: NODE_C")
    print("NETWORK:", chain["network"]["name"])
    print("CHAIN ID:", chain["network"]["chainId"])
    print("BLOCKS:", len(chain["blocks"]))
    print("LATEST HASH:", chain["blocks"][-1]["hash"])
    print("CHAIN VALIDATION: PASS")
    print("LOCAL FILES MODIFIED: NO")
