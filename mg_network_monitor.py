"""Read-only monitor for two local MG-CHAIN test nodes."""

import json
import socket

NODES = {
    "NODE_A": ("127.0.0.1", 7737),
    "NODE_B": ("127.0.0.1", 7738),
}


def read_status(address):
    with socket.create_connection(address, timeout=5) as sock:
        sock.sendall(b'{"action":"status"}\n')
        response = sock.makefile("r").readline(8193)

    if not response or len(response) > 8192:
        raise RuntimeError("Invalid node response")

    data = json.loads(response)

    if data.get("ok") is not True:
        raise RuntimeError("Node rejected status request")

    return data


def main():
    states = {}

    for name, address in NODES.items():
        states[name] = read_status(address)
        print(f"\n{name}")
        print(json.dumps(states[name], indent=2))

    a = states["NODE_A"]
    b = states["NODE_B"]

    fields = ("network", "chain_id", "height", "block_count", "latest_hash")
    differences = [field for field in fields if a.get(field) != b.get(field)]

    print("\n===== NETWORK COMPARISON =====")

    if differences:
        print("STATUS: DIVERGENT")
        print("DIFFERENCES:", ", ".join(differences))
    else:
        print("STATUS: MATCH")
        print("Both nodes report identical status.")

if __name__ == "__main__":
    main()
