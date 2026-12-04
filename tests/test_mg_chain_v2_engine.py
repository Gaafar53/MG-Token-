import unittest
from datetime import datetime, timedelta
import copy
import json
from pathlib import Path

from mg_config import load_config

from mg_chain_v2_engine import (
    ZERO_HASH,
    calculate_hash,
    validate_chain,
)


class MGChainEngineTests(unittest.TestCase):

    def make_block(self, index, transactions, previous_hash):
        block = {
            "index": index,
            "timestamp": "2026-12-04T00:00:00+00:00",
            "type": (
                "MG_V2_GENESIS" if index == 0
                else "LOCAL_TEST_BLOCK"
            ),
            "transactions": transactions,
            "prev_hash": previous_hash,
        }
        block["hash"] = calculate_hash(block)
        return block

    def make_chain(self, transactions=None):
        actual = json.loads(
            Path("mg_chain_v2.json").read_text(encoding="utf-8")
        )
        chain = copy.deepcopy(actual)
        chain["blocks"] = [chain["blocks"][0]]
        config = load_config()
        chain["network"] = {
            "name": config["network"]["name"],
            "chainId": config["network"]["chainId"],
            "currency": config["nativeCurrency"]["symbol"],
            "decimals": config["nativeCurrency"]["decimals"],
        }
        blocks = chain["blocks"]
        genesis = blocks[0]

        if transactions is not None:
            block = self.make_block(
                1, transactions, genesis["hash"]
            )
            genesis_time = datetime.fromisoformat(genesis["timestamp"])
            block["timestamp"] = (
                genesis_time + timedelta(seconds=1)
            ).isoformat()
            block["hash"] = calculate_hash(block)
            blocks.append(block)

        chain["blocks"] = blocks
        return chain

    def test_valid_genesis(self):
        self.assertTrue(validate_chain(self.make_chain()))

    def test_unsigned_local_transaction_accepted(self):
        tx = {
            "sender": "MG_SENDER",
            "recipient": "MG_RECEIVER",
            "amount_units": 100,
            "status": "UNSIGNED_LOCAL_TEST",
        }
        self.assertTrue(validate_chain(self.make_chain([tx])))

    def test_signed_transaction_rejected_by_current_engine(self):
        tx = {
            "sender": "MG_SENDER",
            "recipient": "MG_RECEIVER",
            "amount_units": 100,
            "status": "SIGNED",
        }
        with self.assertRaises(ValueError):
            validate_chain(self.make_chain([tx]))

    def test_tampered_block_hash_rejected(self):
        chain = self.make_chain()
        chain["blocks"][0]["hash"] = "0" * 64

        with self.assertRaises(ValueError):
            validate_chain(chain)

    def test_broken_previous_hash_rejected(self):
        chain = self.make_chain()
        chain["blocks"][0]["prev_hash"] = "1" * 64

        with self.assertRaises(ValueError):
            validate_chain(chain)


if __name__ == "__main__":
    unittest.main()


class MGChainHardeningTests(MGChainEngineTests):

    def test_empty_chain_rejected(self):
        with self.assertRaises(ValueError):
            validate_chain({"blocks": []})

    def test_boolean_block_index_rejected(self):
        chain = self.make_chain()
        chain["blocks"][0]["index"] = True
        chain["blocks"][0]["hash"] = calculate_hash(chain["blocks"][0])
        with self.assertRaises(ValueError):
            validate_chain(chain)

    def test_unknown_genesis_type_rejected(self):
        chain = self.make_chain()
        chain["blocks"][0]["type"] = "UNKNOWN_BLOCK"
        chain["blocks"][0]["hash"] = calculate_hash(chain["blocks"][0])
        with self.assertRaises(ValueError):
            validate_chain(chain)

    def test_invalid_amount_rejected(self):
        tx = {
            "sender": "MG_SENDER",
            "recipient": "MG_RECEIVER",
            "amount_units": -1,
            "status": "UNSIGNED_LOCAL_TEST",
        }
        with self.assertRaises(ValueError):
            validate_chain(self.make_chain([tx]))

    def test_boolean_amount_rejected(self):
        tx = {
            "sender": "MG_SENDER",
            "recipient": "MG_RECEIVER",
            "amount_units": True,
            "status": "UNSIGNED_LOCAL_TEST",
        }
        with self.assertRaises(ValueError):
            validate_chain(self.make_chain([tx]))


    def test_block_timestamp_must_be_strictly_increasing(self):
        tx = {
            "sender": "MG_SENDER",
            "recipient": "MG_RECEIVER",
            "amount_units": 100,
            "status": "UNSIGNED_LOCAL_TEST",
        }
        chain = self.make_chain([tx])
        chain["blocks"][1]["timestamp"] = chain["blocks"][0]["timestamp"]
        chain["blocks"][1]["hash"] = calculate_hash(chain["blocks"][1])

        with self.assertRaises(ValueError):
            validate_chain(chain)

    def test_block_timestamp_must_not_precede_previous_block(self):
        tx = {
            "sender": "MG_SENDER",
            "recipient": "MG_RECEIVER",
            "amount_units": 100,
            "status": "UNSIGNED_LOCAL_TEST",
        }
        chain = self.make_chain([tx])
        chain["blocks"][1]["timestamp"] = "2026-12-03T23:00:00+00:00"
        chain["blocks"][1]["hash"] = calculate_hash(chain["blocks"][1])

        with self.assertRaises(ValueError):
            validate_chain(chain)

    def test_invalid_timestamp_rejected(self):
        tx = {
            "sender": "MG_SENDER",
            "recipient": "MG_RECEIVER",
            "amount_units": 100,
            "status": "UNSIGNED_LOCAL_TEST",
        }
        chain = self.make_chain([tx])
        chain["blocks"][1]["timestamp"] = "NOT-A-DATE"
        chain["blocks"][1]["hash"] = calculate_hash(chain["blocks"][1])

        with self.assertRaises(ValueError):
            validate_chain(chain)

    def test_non_prototype_status_rejected(self):
        chain = self.make_chain()
        chain["status"] = "LIVE"

        with self.assertRaises(ValueError):
            validate_chain(chain)


class MGChainIdentityTests(MGChainEngineTests):

    def test_wrong_network_name_rejected(self):
        from mg_chain_v2_engine import validate_chain

        chain = self.make_chain()
        chain["network"] = {
            "name": "WRONG-NETWORK",
            "chainId": 7737005,
            "currency": "MG",
            "decimals": 18,
        }

        with self.assertRaises(ValueError):
            validate_chain(chain)

    def test_wrong_chain_id_rejected(self):
        chain = self.make_chain()
        chain["network"] = {
            "name": "MG-CHAIN",
            "chainId": 7777,
            "currency": "MG",
            "decimals": 18,
        }

        with self.assertRaises(ValueError):
            validate_chain(chain)

    def test_wrong_currency_rejected(self):
        chain = self.make_chain()
        chain["network"] = {
            "name": "MG-CHAIN",
            "chainId": 7737005,
            "currency": "MGC",
            "decimals": 18,
        }

        with self.assertRaises(ValueError):
            validate_chain(chain)

    def test_wrong_genesis_hash_rejected(self):
        chain = self.make_chain()
        chain["blocks"][0]["hash"] = "a" * 64

        with self.assertRaises(ValueError):
            validate_chain(chain)
