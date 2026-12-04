"""Canonical MG Coin configuration loader (read-only)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

CONFIG_PATH = Path(__file__).parent / "config" / "mg-network.canonical.json"


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        config = json.load(handle)

    network = config.get("network", {})
    currency = config.get("nativeCurrency", {})
    if network.get("name") != "MG-CHAIN":
        raise ValueError("Unexpected network name")
    if network.get("chainId") != 7737005:
        raise ValueError("MG-CHAIN chainId mismatch")
    if currency.get("name") != "MG Coin" or currency.get("symbol") != "MG":
        raise ValueError("Canonical currency identity mismatch")
    if currency.get("decimals") != 18:
        raise ValueError("Unexpected MG Coin decimals")
    return config


if __name__ == "__main__":
    cfg = load_config()
    print(f"{cfg['network']['name']} ({cfg['network']['chainId']})")
    print(f"{cfg['nativeCurrency']['name']} [{cfg['nativeCurrency']['symbol']}]")
