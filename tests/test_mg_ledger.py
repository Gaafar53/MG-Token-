import unittest

from mg_ledger import calculate_balances, get_balance, LedgerError


class LedgerTests(unittest.TestCase):

    def test_unsigned_transaction_is_ignored(self):
        blocks = [{
            "transactions": [{
                "sender": "A",
                "recipient": "B",
                "amount_units": 100,
                "status": "UNSIGNED_LOCAL_TEST"
            }]
        }]
        self.assertEqual(calculate_balances(blocks), {})

    def test_empty_ledger_has_zero_balance(self):
        self.assertEqual(get_balance([], "A"), 0)

    def test_signed_transfer_requires_existing_balance(self):
        blocks = [{
            "transactions": [{
                "tx_id": "tx-1",
                "sender": "A",
                "recipient": "B",
                "amount_units": 10,
                "status": "SIGNED"
            }]
        }]
        with self.assertRaises(LedgerError):
            calculate_balances(blocks)

    def test_duplicate_transaction_id_rejected(self):
        tx = {
            "tx_id": "tx-1",
            "sender": "A",
            "recipient": "B",
            "amount_units": 1,
            "status": "SIGNED"
        }
        blocks = [
            {"transactions": [tx]},
            {"transactions": [tx]}
        ]
        with self.assertRaises(LedgerError):
            calculate_balances(blocks)

    def test_invalid_amount_rejected(self):
        tx = {
            "tx_id": "tx-1",
            "sender": "A",
            "recipient": "B",
            "amount_units": 1.5,
            "status": "SIGNED"
        }
        with self.assertRaises(LedgerError):
            calculate_balances([{"transactions": [tx]}])


if __name__ == "__main__":
    unittest.main()
