"""Local-only MG-CHAIN TCP test node.

Read-only status endpoint. No transaction submission,
wallet access, mining, or chain-file modification.
"""

import json
import socketserver
from pathlib import Path

from mg_chain_v2_engine import validate_chain

HOST = "127.0.0.1"
PORT = 7738
CHAIN_FILE = Path(__file__).parent / "mg_chain_node_b_synced.json"


class NodeHandler(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            request = self.rfile.readline(4097)

            if len(request) > 4096 or not request.endswith(b"\n"):
                return

            message = json.loads(request.decode("utf-8"))

            if message != {"action": "status"}:
                response = {"ok": False, "error": "Unsupported request"}
            else:
                chain = json.loads(CHAIN_FILE.read_text(encoding="utf-8"))
                validate_chain(chain)

                blocks = chain["blocks"]
                response = {
                    "ok": True,
                    "network": chain["network"]["name"],
                    "chain_id": chain["network"]["chainId"],
                    "mode": chain["status"],
                    "height": len(blocks) - 1,
                    "block_count": len(blocks),
                    "latest_hash": blocks[-1]["hash"],
                }

            self.wfile.write(
                (json.dumps(response) + "\n").encode("utf-8")
            )
        except Exception:
            self.wfile.write(b'{"ok":false,"error":"Request failed"}\n')


class LocalServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with LocalServer((HOST, PORT), NodeHandler) as server:
        print(f"MG-CHAIN test node listening on {HOST}:{PORT}")
        server.serve_forever()
