import copy
import json
import unittest
from pathlib import Path

from mg_chain_v2_engine import validate_chain
from mg_config import load_config
from mg_signature import CHAIN_ID, verify_transaction
from mg_chain_v2_integration import (
    validate_chain_integrity,
    calculate_chain_balances,
    IntegrationError,
)


class MGChainIntegrationPreparationTests(unittest.TestCase):

    def setUp(self):
        self.config = load_config()
        self.chain = json.loads(
            Path("mg_chain_v2.json").read_text(encoding="utf-8")
        )

    def test_current_chain_structure_is_valid(self):
        self.assertTrue(validate_chain(self.chain))

    def test_network_identity_matches_config(self):
        network = self.chain["network"]
        canonical = self.config["network"]
        currency = self.config["nativeCurrency"]

        self.assertEqual(network["name"], canonical["name"])
        self.assertEqual(network["chainId"], canonical["chainId"])
        self.assertEqual(network["currency"], currency["symbol"])
        self.assertEqual(network["decimals"], currency["decimals"])

    def test_genesis_matches_canonical_identity(self):
        genesis = self.chain["blocks"][0]

        self.assertEqual(genesis["type"], "MG_V2_GENESIS")
        self.assertEqual(genesis["index"], 0)
        self.assertEqual(genesis["prev_hash"], "0" * 64)
        self.assertEqual(
            genesis["hash"],
            self.config["network"]["genesisHash"],
        )
        self.assertEqual(genesis["transactions"], [])

    def test_wrong_chain_id_rejected_by_signature_verifier(self):
        tx = {
            "chain_id": CHAIN_ID + 1,
            "sender": "MG_TEST",
            "recipient": "MG_RECEIVER",
            "amount_units": 1,
            "nonce": 0,
            "public_key": "00" * 64,
            "signature": "00" * 64,
        }

        valid, reason = verify_transaction(tx)

        self.assertFalse(valid)
        self.assertEqual(reason, "Wrong chain ID")

    def test_unsigned_local_transaction_is_not_a_signed_transaction(self):
        transactions = [
            tx
            for block in self.chain["blocks"]
            for tx in block.get("transactions", [])
            if tx.get("status") == "UNSIGNED_LOCAL_TEST"
        ]

        self.assertTrue(transactions)

        for tx in transactions:
            valid, _ = verify_transaction(tx)
            self.assertFalse(valid)


class MGChainIntegrationValidationTests(unittest.TestCase):

    def setUp(self):
        self.chain = json.loads(
            Path("mg_chain_v2.json").read_text(encoding="utf-8")
        )

    def test_actual_chain_integrity_passes(self):
        result = validate_chain_integrity(self.chain)

        self.assertTrue(result["valid"])
        self.assertEqual(result["mode"], "local_prototype")
        self.assertEqual(result["blocks"], 2)

    def test_wrong_chain_status_rejected(self):
        data = copy.deepcopy(self.chain)
        data["status"] = "mainnet"

        with self.assertRaisesRegex(
            IntegrationError, "Invalid chain status: local_prototype required"
        ):
            validate_chain_integrity(data)

    def test_unknown_block_type_rejected(self):
        data = copy.deepcopy(self.chain)
        data["blocks"][1]["type"] = "UNKNOWN_BLOCK"

        with self.assertRaisesRegex(
            IntegrationError, "Unsupported block type"
        ):
            validate_chain_integrity(data)

    def test_tampered_block_data_rejected(self):
        data = copy.deepcopy(self.chain)
        data["blocks"][1]["timestamp"] = "tampered"

        with self.assertRaisesRegex(
            IntegrationError, "Invalid timestamp at block 1"
        ):
            validate_chain_integrity(data)

    def test_unsigned_transaction_rejected_for_balance_calculation(self):
        with self.assertRaisesRegex(
            IntegrationError, "Unsigned or unsupported transaction"
        ):
            calculate_chain_balances(self.chain)


if __name__ == "__main__":
    unittest.main()
