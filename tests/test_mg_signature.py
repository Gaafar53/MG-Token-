import unittest

from ecdsa import SigningKey, SECP256k1
from mg_signature import create_signed_transaction, verify_transaction


class TestMGSignature(unittest.TestCase):

    def setUp(self):
        self.key = SigningKey.generate(curve=SECP256k1)
        self.tx = create_signed_transaction(
            self.key,
            "MG_TEST_RECEIVER",
            100,
            0,
            "test",
        )

    def test_valid_signature(self):
        self.assertTrue(verify_transaction(self.tx)[0])

    def test_changed_amount_rejected(self):
        tx = dict(self.tx)
        tx["amount_units"] = 200
        self.assertFalse(verify_transaction(tx)[0])

    def test_changed_recipient_rejected(self):
        tx = dict(self.tx)
        tx["recipient"] = "OTHER"
        self.assertFalse(verify_transaction(tx)[0])

    def test_wrong_sender_rejected(self):
        tx = dict(self.tx)
        tx["sender"] = "MG_WRONG"
        self.assertFalse(verify_transaction(tx)[0])

    def test_missing_signature_rejected(self):
        tx = dict(self.tx)
        del tx["signature"]
        self.assertFalse(verify_transaction(tx)[0])

    def test_zero_amount_rejected(self):
        tx = dict(self.tx)
        tx["amount_units"] = 0
        self.assertFalse(verify_transaction(tx)[0])

    def test_boolean_amount_rejected(self):
        tx = dict(self.tx)
        tx["amount_units"] = True
        self.assertFalse(verify_transaction(tx)[0])

    def test_invalid_nonce_rejected(self):
        tx = dict(self.tx)
        tx["nonce"] = -1
        self.assertFalse(verify_transaction(tx)[0])


    def test_wrong_chain_id_rejected(self):
        tx = dict(self.tx)
        tx["chain_id"] = 7777
        self.assertFalse(verify_transaction(tx)[0])

    def test_changed_chain_id_rejected(self):
        tx = dict(self.tx)
        tx["chain_id"] = 7737006
        self.assertFalse(verify_transaction(tx)[0])


    def test_changed_nonce_rejected(self):
        tx = dict(self.tx)
        tx["nonce"] = 1
        self.assertFalse(verify_transaction(tx)[0])

    def test_changed_public_key_rejected(self):
        tx = dict(self.tx)
        other_key = SigningKey.generate(curve=SECP256k1)
        tx["public_key"] = other_key.verifying_key.to_string().hex()
        self.assertFalse(verify_transaction(tx)[0])

    def test_invalid_public_key_hex_rejected(self):
        tx = dict(self.tx)
        tx["public_key"] = "zz" * 64
        self.assertFalse(verify_transaction(tx)[0])

    def test_invalid_signature_hex_rejected(self):
        tx = dict(self.tx)
        tx["signature"] = "zz" * 64
        self.assertFalse(verify_transaction(tx)[0])

    def test_oversized_memo_rejected(self):
        tx = dict(self.tx)
        tx["memo"] = "A" * 281
        self.assertFalse(verify_transaction(tx)[0])

    def test_missing_public_key_rejected(self):
        tx = dict(self.tx)
        del tx["public_key"]
        self.assertFalse(verify_transaction(tx)[0])


    def test_non_string_public_key_rejected(self):
        tx = dict(self.tx)
        tx["public_key"] = None
        valid, reason = verify_transaction(tx)
        self.assertFalse(valid)

    def test_non_string_signature_rejected(self):
        tx = dict(self.tx)
        tx["signature"] = 123
        valid, reason = verify_transaction(tx)
        self.assertFalse(valid)


if __name__ == "__main__":
    unittest.main()
