#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_chain.py — check a receipts file without trusting its author.

Checks:
 1. header parses and declares n + chain_head;
 2. the chain re-walks from GENESIS and the last hash equals chain_head;
 3. the number of rows equals n (truncation detection);
 4. the header is Ed25519-signed with the embedded public key, and the signature
    covers every header field except `sig`.

Exit 0 = OK, 1 = problem. Prints what it checked.
"""
import hashlib
import json
import sys


def main(path):
    lines = [json.loads(l) for l in open(path, encoding="utf-8")]
    head, rows = lines[0], lines[1:]

    ok = True
    prev = "GENESIS"
    for r in rows:
        body = {k: r[k] for k in r if k != "hash"}
        h = hashlib.sha256((prev + json.dumps(body, sort_keys=True, default=str)).encode()).hexdigest()
        if r["hash"] != h:
            print("FAIL record %s: hash mismatch" % r.get("id"))
            ok = False
        prev = r["hash"]

    if len(rows) != head.get("n"):
        print("FAIL truncation: header n=%s rows=%s" % (head.get("n"), len(rows)))
        ok = False
    if prev != head.get("chain_head"):
        print("FAIL chain head mismatch")
        ok = False

    sig = head.get("sig") or {}
    if sig.get("alg") == "ed25519" and sig.get("sig") and sig.get("pub"):
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            body = {k: v for k, v in head.items() if k != "sig"}
            data = json.dumps(body, sort_keys=True).encode()
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["pub"])).verify(
                bytes.fromhex(sig["sig"]), data)
            print("OK signature (ed25519 %s…)" % sig["pub"][:16])
        except Exception as e:
            print("FAIL signature:", str(e)[:80])
            ok = False
    else:
        print("WARN no signature:", sig.get("alg"), sig.get("error", ""))
        ok = False

    print("OK chain n=%s head=%s…" % (len(rows), prev[:16]) if ok else "CHAIN BAD")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
