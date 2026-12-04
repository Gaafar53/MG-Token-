import json
import socket
from mg_chain_v2_engine import validate_chain

HOST = "127.0.0.1"
PORT = 7740

def fetch_chain():
    with socket.create_connection((HOST, PORT), timeout=5) as sock:
        sock.sendall(b'{"action":"get_chain"}\n')
        response = sock.makefile("r").readline(1024 * 1024 + 1)

    data = json.loads(response)
    if data.get("ok") is not True:
        raise RuntimeError("NODE_D rejected request")

    chain = data["chain"]
    validate_chain(chain)

    if chain["network"]["name"] != "MG-CHAIN":
        raise RuntimeError("Wrong network")

    if chain["network"]["chainId"] != 7737005:
        raise RuntimeError("Wrong chain ID")

    return chain

if __name__ == "__main__":
    chain = fetch_chain()
    print("SOURCE: NODE_D")
    print("HEIGHT:", len(chain["blocks"]) - 1)
    print("BLOCKS:", len(chain["blocks"]))
    print("LATEST HASH:", chain["blocks"][-1]["hash"])
    print("VALIDATION: PASS")
