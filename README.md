# HackDzatai — Stellar Payment Request Verifier

Create a Stellar testnet payment request (destination, amount, memo), pay it,
then verify settlement from Horizon and emit a hashed receipt bundle.

Built during Stellar Hacks: Full Orbit (Dec 2026) by HackDzatai — angga
Ramadan working with AI agents. **AI disclosure:** code and docs written with
AI assistance, reviewed/tested by the team; testnet only, no real funds.

## Live testnet proof
- Payment tx: `743607c74a25d553e94a8c7102c6c177bae27566b023141e100e9da06ae13c47`
  (ledger 6248436, 1.5 XLM testnet, memo `hackdzatai-payverify-1`, settled: true)
- From: `GAQNC7EADSL3CJ3ZDFQ5TJMMOPWMCQYCXB7EM6EUCQGIVZ4A24IWYMLK`
- To: `GCLATLRCM7EAAT7KIEF64NWTY2YJ5ICRSEXEWND45MBYNZJVRCT4DOQY`
- Full proof in `proof.json`. Explorer:
  https://stellar.expert/explorer/testnet/tx/743607c74a25d553e94a8c7102c6c177bae27566b023141e100e9da06ae13c47

## How to run
```bash
python3 -m venv .venv && .venv/bin/pip install stellar-sdk pytest
.venv/bin/python -m pytest -q
.venv/bin/python payverify.py request GCLATLRCM7EAAT7KIEF64NWTY2YJ5ICRSEXEWND45MBYNZJVRCT4DOQY 1.5 hackdzatai-payverify-1
.venv/bin/python payverify.py verify '{"destination":"GCLATLRCM7EAAT7KIEF64NWTY2YJ5ICRSEXEWND45MBYNZJVRCT4DOQY","amount_xlm":"1.5","asset":"XLM","memo_text":"hackdzatai-payverify-1","network":"testnet"}' 743607c74a25d553e94a8c7102c6c177bae27566b023141e100e9da06ae13c47
```

## Honest scope
Working: request creation, testnet payment, Horizon settlement verification,
receipt hashing. Not included: mainnet, non-native assets, payment links/QR UI.
License: MIT.
