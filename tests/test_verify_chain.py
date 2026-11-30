"""A verifier that passes everything proves nothing: these tests break the chain and require a failure.

They run against a synthetic chain (no customer data) so this repository can be public and still test the code.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CHAIN = ROOT / "fixtures" / "synthetic_chain.jsonl"


def run(path: pathlib.Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "verify_chain.py"), str(path)],
                          capture_output=True, text=True)


def make(tmp_path: pathlib.Path, mutate) -> pathlib.Path:
    lines = CHAIN.read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines]
    mutate(rows)
    target = tmp_path / "chain.jsonl"
    target.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")
    return target


def test_the_synthetic_chain_verifies():
    done = run(CHAIN)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "OK chain" in done.stdout


def test_an_edited_verdict_fails(tmp_path):
    # id 3 is the planted REFUTED record; changing it to CONFIRMED is the lie the chain must catch
    path = make(tmp_path, lambda rows: [r.update({"verdict": "CONFIRMED"})
                                        for r in rows if r.get("id") == 3])
    done = run(path)
    assert done.returncode == 1
    assert "hash mismatch" in done.stdout


def test_a_truncated_chain_fails(tmp_path):
    path = make(tmp_path, lambda rows: rows.pop())
    done = run(path)
    assert done.returncode == 1
    assert "truncation" in done.stdout


def test_a_forged_header_signature_fails(tmp_path):
    path = make(tmp_path, lambda rows: rows[0]["sig"].update({"sig": "00" * 64}))
    done = run(path)
    assert done.returncode == 1
    assert "signature" in done.stdout.lower()


def test_the_header_says_it_is_synthetic():
    header = json.loads(CHAIN.read_text(encoding="utf-8").splitlines()[0])
    assert header["note"].startswith("SYNTHETIC")
