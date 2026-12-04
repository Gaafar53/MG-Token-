import unittest

from mg_config import load_config
from validate_chain import validate_chain


class MGConfigTests(unittest.TestCase):
    def test_canonical_identity(self):
        config = load_config()
        self.assertEqual(config["network"]["chainId"], 7737005)
        self.assertEqual(config["nativeCurrency"]["symbol"], "MG")
        self.assertEqual(config["nativeCurrency"]["name"], "MG Coin")

    def test_valid_two_block_chain_structure(self):
        genesis_hash = "a" * 64
        chain = [
            {"index": 0, "hash": genesis_hash, "prev_hash": "0" * 64},
            {"index": 1, "hash": "b" * 64, "prev_hash": genesis_hash},
        ]
        self.assertEqual(validate_chain(chain, genesis_hash), [])

    def test_detects_broken_link(self):
        genesis_hash = "a" * 64
        chain = [
            {"index": 0, "hash": genesis_hash, "prev_hash": "0" * 64},
            {"index": 1, "hash": "b" * 64, "prev_hash": "c" * 64},
        ]
        issues = validate_chain(chain, genesis_hash)
        self.assertTrue(any("prev_hash does not match" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
