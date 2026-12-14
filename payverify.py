#!/usr/bin/env python3
"""HackDzatai — Stellar Payment Request Verifier.

Create a payment request (destination, amount, memo), pay it on Stellar
testnet, then verify settlement from Horizon and emit a receipt bundle whose
hash can be anchored. Distinct from the Evidence Agent: this verifies money
movement, not document integrity.
"""
import argparse, hashlib, json, sys, urllib.request

HORIZON = "https://horizon-testnet.stellar.org"
NETWORK_PASSPHRASE = "Test SDF Network ; September 2015"

def make_request(destination: str, amount_xlm: str, memo_text: str) -> dict:
    if len(memo_text.encode()) > 28:
        raise ValueError("memo text must be <= 28 bytes")
    return {"destination": destination, "amount_xlm": amount_xlm,
            "asset": "XLM", "memo_text": memo_text, "network": "testnet"}

def pay(request: dict, secret: str) -> dict:
    from stellar_sdk import Keypair, Server, TransactionBuilder, Asset, TextMemo
    kp = Keypair.from_secret(secret)
    server = Server(HORIZON)
    account = server.load_account(kp.public_key)
    tx = (TransactionBuilder(account, NETWORK_PASSPHRASE, base_fee=100)
          .append_payment_op(request["destination"], Asset.native(), request["amount_xlm"])
          .add_memo(TextMemo(request["memo_text"]))
          .set_timeout(60).build())
    tx.sign(kp)
    resp = server.submit_transaction(tx)
    return {"tx_hash": resp["hash"], "ledger": resp["ledger"], "from": kp.public_key}

def verify_settlement(request: dict, tx_hash: str) -> dict:
    with urllib.request.urlopen(f"{HORIZON}/transactions/{tx_hash}/operations", timeout=20) as r:
        ops = json.load(r)["_embedded"]["records"]
    with urllib.request.urlopen(f"{HORIZON}/transactions/{tx_hash}", timeout=20) as r:
        tx = json.load(r)
    payments = [o for o in ops if o["type"] == "payment"]
    ok = bool(payments) and tx.get("successful", False) \
        and payments[0]["to"] == request["destination"] \
        and float(payments[0]["amount"]) == float(request["amount_xlm"]) \
        and tx.get("memo") == request["memo_text"]
    receipt = {"request": request, "tx_hash": tx_hash, "settled": ok,
               "ledger": tx.get("ledger"), "created_at": tx.get("created_at")}
    receipt["receipt_sha256"] = hashlib.sha256(
        json.dumps(receipt, sort_keys=True).encode()).hexdigest()
    return receipt

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("request"); r.add_argument("destination"); r.add_argument("amount"); r.add_argument("memo")
    v = sub.add_parser("verify"); v.add_argument("request_json"); v.add_argument("tx_hash")
    args = p.parse_args()
    if args.cmd == "request":
        print(json.dumps(make_request(args.destination, args.amount, args.memo), indent=2))
    else:
        receipt = verify_settlement(json.loads(args.request_json), args.tx_hash)
        print(json.dumps(receipt, indent=2))
        sys.exit(0 if receipt["settled"] else 1)

if __name__ == "__main__":
    main()
