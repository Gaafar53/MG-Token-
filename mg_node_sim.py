"""In-memory simulation of isolated MG-CHAIN test nodes.

This module performs no networking, mining, signing, or chain-file writes.
"""

from copy import deepcopy

from mg_chain_v2_engine import validate_chain


class NodeSimulationError(ValueError):
    pass


class LocalNode:
    def __init__(self, node_id, chain):
        if not isinstance(node_id, str) or not node_id.strip():
            raise NodeSimulationError("Invalid node ID")

        if not isinstance(chain, dict):
            raise NodeSimulationError("Chain must be an object")

        self.node_id = node_id
        self._chain = deepcopy(chain)

    def validate(self):
        try:
            validate_chain(self._chain)
        except (ValueError, TypeError, KeyError) as exc:
            return {
                "node_id": self.node_id,
                "valid": False,
                "error": str(exc),
            }

        blocks = self._chain["blocks"]

        return {
            "node_id": self.node_id,
            "valid": True,
            "chain_id": self._chain["network"]["chainId"],
            "height": len(blocks) - 1,
            "block_count": len(blocks),
            "latest_hash": blocks[-1]["hash"],
        }

    def snapshot(self):
        return deepcopy(self._chain)


def compare_nodes(node_a, node_b):
    if not isinstance(node_a, LocalNode) or not isinstance(node_b, LocalNode):
        raise NodeSimulationError("Both arguments must be LocalNode objects")

    state_a = node_a.validate()
    state_b = node_b.validate()

    if not state_a["valid"] or not state_b["valid"]:
        return {
            "status": "INVALID",
            "node_a": state_a,
            "node_b": state_b,
        }

    chain_a = node_a.snapshot()
    chain_b = node_b.snapshot()

    hashes_a = [block["hash"] for block in chain_a["blocks"]]
    hashes_b = [block["hash"] for block in chain_b["blocks"]]

    same_network = chain_a["network"] == chain_b["network"]
    same_blocks = hashes_a == hashes_b

    return {
        "status": "MATCH" if same_network and same_blocks else "DIVERGENT",
        "same_network": same_network,
        "same_blocks": same_blocks,
        "node_a_height": state_a["height"],
        "node_b_height": state_b["height"],
        "node_a_latest_hash": state_a["latest_hash"],
        "node_b_latest_hash": state_b["latest_hash"],
    }
