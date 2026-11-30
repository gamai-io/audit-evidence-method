#!/usr/bin/env python3
"""Express this run's evidence as proofgate receipts, so one verifier can read both.

The original chain is signed with a raw Ed25519 signature over canonical JSON (`verify_chain.py`). proofgate
signs the same primitive shape with SSHSIG over the receipt hash, so a conversion cannot preserve authenticity
by itself: the original signature stays inside `meta` and the original verifier stays the authority for it.
What the conversion buys is that a proofgate verifier can walk the chain, check every hash and every link, and
see the original signature as data.

    python3 tools/to_proofgate.py --out out/proofgate
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load(path: pathlib.Path) -> tuple[dict, list[dict]]:
    lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return lines[0], lines[1:]


def convert(head: dict, rows: list[dict]) -> list[dict]:
    from proofgate_runtime import receipts as pg
    out: list[dict] = []
    prev = "GENESIS"
    for row in rows:
        intent = {"id": row.get("id"), "task": row.get("task"), "planted": row.get("planted")}
        result = {"verdict": row.get("verdict"), "claim": row.get("claim"),
                  "observed": row.get("observed"),
                  "claim_sql_sha256": row.get("claim_sql_sha256")}
        meta = {"source": "audit-evidence", "original_hash": row.get("hash"),
                "head_signature": head.get("sig"), "head_public_key": head.get("pub")}
        receipt = pg.make_receipt(intent, result, prev_hash=prev, meta=meta)
        prev = receipt["receipt_hash"]
        out.append(receipt)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--receipts", default=str(ROOT / "fixtures" / "synthetic_chain.jsonl"))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    head, rows = load(pathlib.Path(args.receipts))
    converted = convert(head, rows)
    target = pathlib.Path(args.out)
    target.mkdir(parents=True, exist_ok=True)
    (target / "receipts.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in converted),
        encoding="utf-8")
    (target / "bundle.json").write_text(json.dumps({
        "format": "audit-evidence-proofgate/1",
        "source_records": len(rows),
        "chain_head": converted[-1]["receipt_hash"] if converted else "GENESIS",
        "note": ("converted for structural verification by proofgate-runtime; the original Ed25519 head "
                 "signature is preserved in each receipt's meta and remains the authority for authenticity"),
    }, indent=1) + "\n", encoding="utf-8")
    print("wrote %d receipts to %s" % (len(converted), target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
