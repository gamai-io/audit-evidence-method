#!/usr/bin/env python3
"""Produce a publishable copy of the receipts: verdicts and hashes stay, identifiers do not.

The published run lives on a customer's ERP host; the host name, the database name and the task texts are
internal. This rewrites those fields, keeps the chain structure and every verdict/count, and writes a new
directory that can be reviewed before anything is made public.

    python3 tools/sanitize.py --out /tmp/audit-public
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPLACEMENTS = {
    "server": "erp-host",
    "db_name": "erp_db",
    "db": "erp_db",
}


def scrub(obj, key=""):
    if isinstance(obj, dict):
        return {k: scrub(v, k) for k, v in obj.items()}
    if isinstance(obj, list):
        return [scrub(v, key) for v in obj]
    if isinstance(obj, str):
        if key in REPLACEMENTS:
            return REPLACEMENTS[key]
        if key == "task":
            # keep a stable fingerprint so a reader can tell tasks apart, not what they were
            return "task-" + hashlib.sha256(obj.encode()).hexdigest()[:8]
        return re.sub(r"\b(WIN-[A-Z0-9]+|vp20\d\d|mp20\d\d|kupdob)\b", "[redacted]", obj)
    return obj


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in ("receipts_mp2024.jsonl", "claims_mp2024.jsonl", "receipts_model.jsonl",
                 "claims_model.jsonl"):
        source = ROOT / name
        if not source.exists():
            continue
        rows = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line]
        (out / name).write_text("".join(json.dumps(scrub(r), ensure_ascii=False, sort_keys=True) + "\n"
                                        for r in rows), encoding="utf-8")
        print("wrote", out / name)
    for name in ("REPORT_v2.md", "LIMITS.md", "README.md", "SECURITY.md"):
        source = ROOT / name
        if source.exists():
            text = re.sub(r"\b(WIN-[A-Z0-9]+|vp20\d\d|mp20\d\d|kupdob)\b", "[redacted]",
                          source.read_text(encoding="utf-8"))
            (out / name).write_text(text, encoding="utf-8")
    print("\nreview the output by hand before publishing: hashes of a redacted corpus no longer verify "
          "against the original chain, and the README must say that")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
