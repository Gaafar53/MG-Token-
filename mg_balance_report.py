import json
from pathlib import Path
from mg_ledger import calculate_balances

chain_path = Path("mg_chain_v2.json")

with chain_path.open(encoding="utf-8") as f:
    chain = json.load(f)

balances = calculate_balances(chain["blocks"])

print("MG-CHAIN BALANCE REPORT")
print("Network:", chain["network"]["name"])
print("Chain ID:", chain["network"]["chainId"])
print("Mode:", chain["status"])
print("")

if not balances:
    print("No verified spendable balances.")
else:
    for address, amount in sorted(balances.items()):
        print(address, ":", amount, "base units")

print("")
print("Unsigned test transactions: ignored")
print("Issuance: disabled")
