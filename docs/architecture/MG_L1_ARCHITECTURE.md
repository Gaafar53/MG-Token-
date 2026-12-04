# MG-CHAIN Layer 1 Architecture

Status: DEVELOPMENT - NOT MAINNET READY

## Network Identity
- Network: MG-CHAIN
- Chain ID: 7737005
- Native Coin: MG Coin
- Symbol: MG
- Decimals: 18
- Architecture: Independent Layer 1

## Core Technology
- Blockchain framework: Cosmos SDK
- Consensus engine: CometBFT
- Language: Go
- Cryptography: Audited framework implementations
- Networking: CometBFT P2P
- API: RPC and application APIs

## Required Modules
- Account management
- Native bank transfers
- Transaction authentication
- Nonce and replay protection
- Fee handling
- Validator management
- Staking and governance
- Genesis validation
- State persistence
- Block and transaction indexing

## Security Requirements
- No custom consensus cryptography
- No plaintext private-key storage
- No hardcoded secrets
- Independent validator operators
- Reproducible builds
- Automated tests and failure recovery
- Independent security audit

## Migration Rules
- Preserve existing MG-CHAIN files.
- Preserve legacy backups.
- Do not silently import legacy balances.
- Do not issue real assets during development.
- Verify genesis identity before migration.

## Release Gates
1. Local development network
2. Multi-node test network
3. Adversarial and security testing
4. Independent audit
5. Legal and operational review
6. Controlled production launch

Current status: LOCAL PROTOTYPE
Production assets: NOT ENABLED
