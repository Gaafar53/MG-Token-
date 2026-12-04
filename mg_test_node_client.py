"""Read-only client for the local MG-CHAIN test node."""

import json
import socket

HOST = "127.0.0.1"
PORT = 7737
EXPECTED_NETWORK = "MG-CHAIN"
EXPECTED_CHAIN_ID = 7737005


def get_node_status():
    with socket.create_connection((HOST, PORT), timeout=5) as sock:
        sock.sendall(b'{"action":"status"}\n')
        response = sock.makefile("r").readline(8193)

    if not response or len(response) > 8192:
        raise RuntimeError("Invalid response")

    data = json.loads(response)

    if data.get("ok") is not True:
        raise RuntimeError("Node rejected the request")

    if data.get("network") != EXPECTED_NETWORK:
        raise RuntimeError("Wrong network")

    if data.get("chain_id") != EXPECTED_CHAIN_ID:
        raise RuntimeError("Wrong chain ID")

    return data


if __name__ == "__main__":
    status = get_node_status()
    print(json.dumps(status, indent=2))
    print("NETWORK IDENTITY: VERIFIED")
