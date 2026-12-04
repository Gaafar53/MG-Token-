import unittest

from ecdsa import SigningKey, SECP256k1
from mg_signature import create_signed_transaction
from mg_signed_ledger import (
    calculate_signed_balances,
    transaction_id,
    SignedLedgerError,
)


class TestSignedLedger(unittest.TestCase):

    def setUp(self):
        self.key = SigningKey.generate(curve=SECP256k1)
        self.tx = create_signed_transaction(
            self.key, "MG_RECEIVER", 40, 0, "test"
        )
        self.tx["status"] = "SIGNED"
        self.tx["tx_id"] = transaction_id(self.tx)

    def test_valid_transfer(self):
        balances = calculate_signed_balances(
            [{"transactions": [self.tx]}],
            {self.tx["sender"]: 100},
        )
        self.assertEqual(balances[self.tx["sender"]], 60)
        self.assertEqual(balances["MG_RECEIVER"], 40)

    def test_unsigned_transaction_ignored(self):
        tx = dict(self.tx)
        tx["status"] = "UNSIGNED_LOCAL_TEST"

        balances = calculate_signed_balances(
            [{"transactions": [tx]}],
            {self.tx["sender"]: 100},
        )
        self.assertEqual(balances[self.tx["sender"]], 100)

    def test_unknown_transaction_status_rejected(self):
        tx = dict(self.tx)
        tx["status"] = "UNKNOWN"
        tx["tx_id"] = transaction_id(tx)

        with self.assertRaisesRegex(
            SignedLedgerError, "Unsupported transaction status"
        ):
            calculate_signed_balances(
                [{"transactions": [tx]}],
                {self.tx["sender"]: 100},
            )

    def test_missing_transaction_status_rejected(self):
        tx = dict(self.tx)
        tx.pop("status")

        with self.assertRaisesRegex(
            SignedLedgerError, "Unsupported transaction status"
        ):
            calculate_signed_balances(
                [{"transactions": [tx]}],
                {self.tx["sender"]: 100},
            )

    def test_insufficient_balance_rejected(self):
        with self.assertRaises(SignedLedgerError):
            calculate_signed_balances(
                [{"transactions": [self.tx]}],
                {self.tx["sender"]: 10},
            )

    def test_tampered_amount_rejected(self):
        tx = dict(self.tx)
        tx["amount_units"] = 50
        with self.assertRaises(SignedLedgerError):
            calculate_signed_balances(
                [{"transactions": [tx]}],
                {self.tx["sender"]: 100},
            )

    def test_wrong_nonce_rejected(self):
        key = self.key
        tx = create_signed_transaction(
            key, "MG_RECEIVER", 10, 1, "wrong nonce"
        )
        tx["status"] = "SIGNED"
        tx["tx_id"] = transaction_id(tx)

        with self.assertRaises(SignedLedgerError):
            calculate_signed_balances(
                [{"transactions": [tx]}],
                {self.tx["sender"]: 100},
            )

    def test_duplicate_transaction_rejected(self):
        with self.assertRaises(SignedLedgerError):
            calculate_signed_balances(
                [{"transactions": [self.tx, self.tx]}],
                {self.tx["sender"]: 100},
            )


    def test_sequential_nonces_are_accepted(self):
        second = create_signed_transaction(
            self.key, "MG_RECEIVER_2", 30, 1, "second"
        )
        second["status"] = "SIGNED"
        second["tx_id"] = transaction_id(second)

        balances = calculate_signed_balances(
            [{"transactions": [self.tx, second]}],
            {self.tx["sender"]: 100},
        )

        self.assertEqual(balances[self.tx["sender"]], 30)
        self.assertEqual(balances["MG_RECEIVER"], 40)
        self.assertEqual(balances["MG_RECEIVER_2"], 30)

    def test_reused_nonce_is_rejected(self):
        second = create_signed_transaction(
            self.key, "MG_RECEIVER_2", 10, 0, "reused nonce"
        )
        second["status"] = "SIGNED"
        second["tx_id"] = transaction_id(second)

        with self.assertRaises(SignedLedgerError):
            calculate_signed_balances(
                [{"transactions": [self.tx, second]}],
                {self.tx["sender"]: 100},
            )

    def test_wrong_chain_id_rejected(self):
        tx = dict(self.tx)
        tx["chain_id"] = 7777
        tx["tx_id"] = transaction_id(tx)
        with self.assertRaises(SignedLedgerError):
            calculate_signed_balances(
                [{"transactions": [tx]}],
                {self.tx["sender"]: 100},
            )

    def test_changed_chain_id_rejected(self):
        tx = dict(self.tx)
        tx["chain_id"] = 7737006
        tx["tx_id"] = transaction_id(tx)
        with self.assertRaises(SignedLedgerError):
            calculate_signed_balances(
                [{"transactions": [tx]}],
                {self.tx["sender"]: 100},
            )

if __name__ == "__main__":
    unittest.main()
