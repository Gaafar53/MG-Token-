"""Local-only MG-CHAIN read-only test node."""

import json
import socketserver
from pathlib import Path

from mg_chain_v2_engine import validate_chain

HOST = "127.0.0.1"
PORT = 7740
CHAIN_FILE = Path(__file__).parent / "mg_chain_replica_test.json"
MAX_REQUEST = 4096
MAX_RESPONSE = 1024 * 1024


class NodeHandler(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            request = self.rfile.readline(MAX_REQUEST + 1)

            if (
                len(request) > MAX_REQUEST
                or not request.endswith(b"\n")
            ):
                return

            message = json.loads(request.decode("utf-8"))

            if message == {"action": "status"}:
                chain = json.loads(
                    CHAIN_FILE.read_text(encoding="utf-8")
                )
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

            elif message == {"action": "get_chain"}:
                chain = json.loads(
                    CHAIN_FILE.read_text(encoding="utf-8")
                )
                validate_chain(chain)

                response = {
                    "ok": True,
                    "chain": chain,
                }

            else:
                response = {
                    "ok": False,
                    "error": "Unsupported request",
                }

            payload = (
                json.dumps(response, ensure_ascii=False) + "\n"
            ).encode("utf-8")

            if len(payload) > MAX_RESPONSE:
                payload = b'{"ok":false,"error":"Response too large"}\n'

            self.wfile.write(payload)

        except Exception:
            self.wfile.write(
                b'{"ok":false,"error":"Request failed"}\n'
            )


class LocalServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with LocalServer((HOST, PORT), NodeHandler) as server:
        print(f"MG-CHAIN test node listening on {HOST}:{PORT}")
        server.serve_forever()
