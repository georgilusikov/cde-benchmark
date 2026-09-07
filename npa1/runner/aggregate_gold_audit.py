#!/usr/bin/env python3
"""Aggregate independent held-out gold audits; fail closed on any missing/fail."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOLD = ROOT / "heldout"
AUDITS = ["audit_clear.json", "audit_composite.json", "audit_mismatch.json", "audit_underdetermined.json"]
all_rows = []
errors = []
for name in AUDITS:
    p = HOLD / name
    if not p.exists():
        errors.append(f"missing {name}")
        continue
    try:
        rows = json.loads(p.read_text())
    except Exception as e:
        errors.append(f"invalid {name}: {e}")
        continue
    if not isinstance(rows, list) or len(rows) != 15:
        errors.append(f"{name}: count={len(rows) if isinstance(rows,list) else 'non-list'} expected 15")
        continue
    all_rows.extend(rows)
ids = [r.get("id") for r in all_rows]
if len(ids) != 60:
    errors.append(f"audit total={len(ids)} expected 60")
if len(set(ids)) != len(ids):
    errors.append("duplicate audit ids")
failed = [r for r in all_rows if r.get("pass") is not True]
if failed:
    errors.append(f"failed audits={len(failed)}")
summary = {
    "count": len(all_rows),
    "pass_count": sum(r.get("pass") is True for r in all_rows),
    "failed_ids": [r.get("id") for r in failed],
    "errors": errors,
    "audits": AUDITS,
    "evaluator_calls_performed": 0,
}
(HOLD / "GOLD_AUDIT.json").write_text(json.dumps({"summary": summary, "rows": all_rows}, indent=2, ensure_ascii=False) + "\n")
print(json.dumps(summary, indent=2, ensure_ascii=False))
raise SystemExit(1 if errors else 0)
