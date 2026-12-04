"""Local-only continuous replica for MG-CHAIN test data."""

import json
import time
from pathlib import Path
from datetime import datetime

from mg_sync_client import fetch_chain
from mg_chain_v2_engine import validate_chain

TARGET = Path("mg_chain_node_b_synced.json")
INTERVAL = 5


def sync_once():
    source = fetch_chain()
    validate_chain(source)

    if not TARGET.exists():
        raise RuntimeError("Replica file is missing")

    replica = json.loads(TARGET.read_text(encoding="utf-8"))
    validate_chain(replica)

    source_blocks = source["blocks"]
    replica_blocks = replica["blocks"]

    if source["network"] != replica["network"]:
        raise RuntimeError("Network mismatch")

    if len(source_blocks) < len(replica_blocks):
        raise RuntimeError("Rollback refused")

    if source_blocks[:len(replica_blocks)] != replica_blocks:
        raise RuntimeError("Chain divergence; update refused")

    if len(source_blocks) > len(replica_blocks):
        temporary = TARGET.with_suffix(".json.tmp")
        try:
            temporary.write_text(
                json.dumps(source, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            check = json.loads(temporary.read_text(encoding="utf-8"))
            validate_chain(check)

            if check != source:
                raise RuntimeError("Saved copy verification failed")

            temporary.replace(TARGET)
        except Exception:
            temporary.unlink(missing_ok=True)
            raise

        return "UPDATED", len(source_blocks) - 1

    if source != replica:
        raise RuntimeError("Unexpected data difference")

    return "MATCH", len(replica_blocks) - 1


def main():
    print("MG-CHAIN CONTINUOUS REPLICA")
    print("Source: NODE_C on 127.0.0.1:7739")
    print("Target:", TARGET)
    print("Interval:", INTERVAL, "seconds")
    print("Press CTRL+C to stop")

    while True:
        try:
            status, height = sync_once()
            stamp = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )
            print(stamp, "|", status, "| Height:", height)
        except Exception as exc:
            print("SYNC ERROR:", str(exc))

        time.sleep(INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nReplica stopped.")
