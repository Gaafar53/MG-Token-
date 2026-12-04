import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mg_tx_rules import validate_transaction, is_valid_transaction

class TransactionRulesTests(unittest.TestCase):
    def setUp(self):
        self.tx = {
            "from": "TEST_A",
            "to": "TEST_B",
            "amount_units": 1000000000000000000,
            "memo": "MG local test"
        }

    def test_valid_transaction(self):
        self.assertTrue(is_valid_transaction(self.tx))

    def test_reject_zero_amount(self):
        tx = dict(self.tx, amount_units=0)
        self.assertIn("Amount must be greater than zero",
                      validate_transaction(tx))

    def test_reject_negative_amount(self):
        tx = dict(self.tx, amount_units=-1)
        self.assertTrue(validate_transaction(tx))

    def test_reject_float_amount(self):
        tx = dict(self.tx, amount_units=1.5)
        self.assertIn("Amount must be an integer",
                      validate_transaction(tx))

    def test_reject_same_sender_and_receiver(self):
        tx = dict(self.tx, to="TEST_A")
        self.assertIn("Sender and receiver must differ",
                      validate_transaction(tx))

    def test_reject_missing_sender(self):
        tx = dict(self.tx)
        del tx["from"]
        self.assertTrue(validate_transaction(tx))

    def test_reject_non_object(self):
        self.assertTrue(validate_transaction([]))

    def test_reject_same_addresses_with_surrounding_spaces(self):
        tx = dict(self.tx, **{"from": "TEST_A ", "to": "TEST_A"})
        self.assertIn(
            "Sender and receiver must differ",
            validate_transaction(tx)
        )

    def test_reject_whitespace_only_sender(self):
        tx = dict(self.tx, **{"from": "   "})
        self.assertIn("Invalid sender", validate_transaction(tx))

    def test_reject_whitespace_only_receiver(self):
        tx = dict(self.tx, to="   ")
        self.assertIn("Invalid receiver", validate_transaction(tx))

    def test_reject_non_string_memo(self):
        tx = dict(self.tx, memo=123)
        self.assertIn("Memo must be text", validate_transaction(tx))

if __name__ == "__main__":
    unittest.main()
