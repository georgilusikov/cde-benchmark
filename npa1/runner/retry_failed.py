#!/usr/bin/env python3
"""Retry failed/empty cells in a run dir until clean or max rounds (NPA-1.1 two-call)."""
from __future__ import annotations

import json
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "runner"))
from run import run_one  # noqa: E402

run_dir = Path(sys.argv[1])
model = sys.argv[2] if len(sys.argv) > 2 else "gemini-3.6-flash-high"
max_rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 4
cases = {c["id"]: c for c in json.loads((ROOT / "dev" / "cases.json").read_text())}


def needs_retry(r):
    if r.get("stage1_error"):
        return True
    out = r.get("stage1_out") or {}
    raw = (r.get("stage1_raw") or "").strip()
    gate = (r.get("gate1_raw") or "").strip()
    if r["system"] == "B5":
        if not raw and not out:
            return True
        return False
    # NPA / Oracle: need gate route
    if not out.get("route"):
        if not gate and not raw:
            return True
        return True
    # TASK path must have solver body (two-call)
    if str(out.get("route")).upper() == "TASK":
        solver = (r.get("solver1_raw") or "").strip()
        # stage1_raw is solver on TASK path; allow either
        if not solver and not raw:
            return True
    return False


for round_i in range(1, max_rounds + 1):
    raw = [json.loads(x) for x in (run_dir / "raw_outputs.jsonl").read_text().splitlines()]
    jobs = []
    for r in raw:
        if needs_retry(r):
            jobs.append(
                {
                    "case": cases[r["case_id"]],
                    "system": r["system"],
                    "run": r["run"],
                    "key": (r["case_id"], r["system"], r["run"]),
                }
            )
    print(json.dumps({"round": round_i, "retry_jobs": len(jobs)}), flush=True)
    if not jobs:
        break
    shutil.copy(run_dir / "raw_outputs.jsonl", run_dir / f"raw_outputs_pre_retry_r{round_i}.jsonl")
    time.sleep(2)
    with ThreadPoolExecutor(max_workers=6) as ex:
        new_rows = [
            f.result()
            for f in as_completed([ex.submit(run_one, j, "agy", model) for j in jobs])
        ]
    idx = {(r["case_id"], r["system"], r["run"]): i for i, r in enumerate(raw)}
    for nr in new_rows:
        k = (nr["case_id"], nr["system"], nr["run"])
        if k in idx:
            raw[idx[k]] = nr
    raw.sort(key=lambda r: (r["case_id"], r["run"], r["system"]))
    (run_dir / "raw_outputs.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in raw)
    )
    left = sum(1 for r in raw if needs_retry(r))
    print(
        json.dumps(
            {
                "round_done": round_i,
                "still_need_retry": left,
                "stage1_errors": sum(bool(r.get("stage1_error")) for r in raw),
                "empty_raw": sum(1 for r in raw if not (r.get("stage1_raw") or "").strip()),
                "contamination_flags": sum(1 for r in raw if r.get("solver_saw_gate_output")),
            }
        ),
        flush=True,
    )
    if left == 0:
        break
    time.sleep(5)

print(json.dumps({"final_need_retry": sum(1 for r in raw if needs_retry(r))}), flush=True)
