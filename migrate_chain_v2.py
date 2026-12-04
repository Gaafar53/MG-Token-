import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

source = Path("mg_chain.json")
backup = Path("mg_chain.legacy.backup.json")
output = Path("mg_chain_v2.json")

if not source.exists() or not backup.exists():
    raise SystemExit("ERROR: Original or backup file is missing")

original = source.read_bytes()
backup_data = backup.read_bytes()

source_hash = hashlib.sha256(original).hexdigest()
backup_hash = hashlib.sha256(backup_data).hexdigest()

if source_hash != backup_hash:
    raise SystemExit("ERROR: Backup does not match original")

if output.exists():
    raise SystemExit("ERROR: mg_chain_v2.json already exists; refusing to overwrite")

legacy_blocks = json.loads(original.decode("utf-8"))

if not isinstance(legacy_blocks, list):
    raise SystemExit("ERROR: Legacy chain must be a JSON list")

v2 = {
    "formatVersion": 2,
    "network": {
        "name": "MG-CHAIN",
        "chainId": 7737005,
        "currency": "MG",
        "decimals": 18
    },
    "status": "legacy_import_unverified",
    "createdAt": datetime.now(timezone.utc).isoformat(),
    "source": {
        "file": "mg_chain.json",
        "sha256": source_hash,
        "backup": "mg_chain.legacy.backup.json",
        "backupSha256": backup_hash
    },
    "blocks": [],
    "archivedLegacyBlocks": legacy_blocks,
    "migrationWarnings": [
        "Legacy genesis prev_hash has 40 zeroes instead of 64.",
        "Legacy block 1 has no prev_hash.",
        "Legacy block hashes have not been independently verified.",
        "Archived legacy records are not confirmed transactions."
    ],
    "futureBlockRules": {
        "hashAlgorithm": "SHA-256",
        "hashInput": "Canonical UTF-8 JSON of all block fields except hash",
        "linkField": "prev_hash",
        "note": "New blocks must pass validation before acceptance."
    }
}

output.write_text(
    json.dumps(v2, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8"
)

print("MG-CHAIN V2 archive created successfully")
print("Legacy records archived:", len(legacy_blocks))
print("Verified new blocks:", len(v2["blocks"]))
print("Original SHA256:", source_hash)
print("Output:", output)
