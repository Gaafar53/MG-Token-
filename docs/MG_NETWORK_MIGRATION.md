# MG Coin network configuration

This branch establishes the canonical development identity for MG Coin without changing or deleting any existing project files.

## Canonical development identity

- Network: `MG-CHAIN`
- Chain ID: `7737005`
- Native coin: `MG Coin`
- Symbol: `MG`
- Decimals: `18`
- Target total supply: `1,000,000 MG`
- Target genesis allocation: `100,000 MG`

These values are configuration targets drawn from the existing project files. They are not proof that a live network, supply, or consensus mechanism has been deployed or independently verified.

## Conflicts found

- `MG_NATIVE_COIN.json` and `chain.py` identify chain ID `7737005`.
- `mg-network.json` identifies chain ID `7777` and symbol `MGC`.
- The existing `mg-network.json` address must not be assumed to be an MG native-coin address.
- The existing RPC and explorer URLs are not designated as canonical until their responses and chain identity are verified.

## Safe migration policy

1. Treat `config/mg-network.canonical.json` as the canonical development configuration.
2. Keep all legacy files and chain data unchanged in this branch.
3. Do not merge, rewrite, or reinterpret old balances, addresses, or transaction records automatically.
4. Verify the genesis block and live RPC chain ID before enabling wallet connections.
5. Audit transaction signatures, sender-to-public-key binding, reward authorization, and peer synchronization before running a public node.
6. Never commit private keys, seed phrases, or wallet secrets.

## Next engineering steps

- Add automated checks that reject mismatched chain IDs and symbols.
- Implement address derivation and sender/public-key binding consistently.
- Restrict system reward creation to the block-validation path.
- Validate the full chain, including genesis, timestamps, difficulty, and transaction rules.
- Add a read-only health/RPC endpoint after the node implementation is reviewed.
