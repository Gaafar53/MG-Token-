"""Continuous read-only monitor for local MG-CHAIN test nodes."""

import json
import socket
import time
from datetime import datetime

NODES = {
    "NODE_A": ("127.0.0.1", 7737),
    "NODE_B": ("127.0.0.1", 7738),
    "NODE_C": ("127.0.0.1", 7739),
}

INTERVAL = 5


def get_status(address):
    with socket.create_connection(address, timeout=5) as sock:
        sock.sendall(b'{"action":"status"}\n')
        response = sock.makefile("r").readline(8193)

    if not response or len(response) > 8192:
        raise RuntimeError("Invalid response")

    data = json.loads(response)

    if data.get("ok") is not True:
        raise RuntimeError(data.get("error", "Node error"))

    return data


def main():
    print("MG-CHAIN CONTINUOUS MONITOR")
    print("Interval:", INTERVAL, "seconds")
    print("Press CTRL+C to stop")

    while True:
        states = {}
        errors = {}

        for name, address in NODES.items():
            try:
                states[name] = get_status(address)
            except Exception as exc:
                errors[name] = str(exc)

        print("\n" + "=" * 48)
        print(datetime.now().astimezone().isoformat(timespec="seconds"))

        for name, state in states.items():
            print(
                f"{name}: ONLINE | "
                f"Height={state.get('height')} | "
                f"Hash={state.get('latest_hash', '')[:16]}"
            )

        for name, error in errors.items():
            print(f"{name}: OFFLINE/ERROR | {error}")

        if len(states) == len(NODES):
            identities = {
                (
                    s.get("network"),
                    s.get("chain_id"),
                    s.get("height"),
                    s.get("latest_hash"),
                )
                for s in states.values()
            }

            print(
                "NETWORK STATUS:",
                "MATCH" if len(identities) == 1 else "DIVERGENT"
            )
        else:
            print("NETWORK STATUS: INCOMPLETE")

        time.sleep(INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nMonitor stopped.")
