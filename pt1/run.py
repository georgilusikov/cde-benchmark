#!/usr/bin/env python3
"""PT-1 runner: B5 vs B5+proof-tests (PT) vs PT+terms (PTT), single call each.

Reuses the frozen NPA-1 brief builder and freeform adapter; writes rows in the
shape npa1/runner/judge_semantic.py already reads.
  python3 pt1/run.py --mode agy --model gemini-4-hydrogen-high --runs 3 --out pt1/results/heldout_task_v1
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PT1 = Path(__file__).resolve().parent
REPO = PT1.parent
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("npa1_run", REPO / "npa1" / "runner" / "run.py")
npa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(npa)  # frozen NPA-1 brief builder, adapter and agy call

PROMPTS = {"B5": PT1 / "prompts" / "b5.md", "PT": PT1 / "prompts" / "pt.md", "PTT": PT1 / "prompts" / "pt_terms.md"}
DEFAULT_CASES = REPO / "npa1" / "heldout" / "cases.json"


def mock_text(system: str, case: dict) -> str:
    reqs = "\n".join(f"R{i+1} | {r} | test" for i, r in enumerate(case.get("stage2_requirements") or []))
    extra = "\nControl: correct input passes silently." if system != "B5" else ""
    return f"SUCCESS\n-\nREQUIREMENTS + TESTS\n{reqs}{extra}\nDEFECT STATUS: PASS\nDECISION READINESS: READY"


def run_one(job: dict, mode: str, model: str) -> dict:
    case, system, run = job["case"], job["system"], job["run"]
    full = PROMPTS[system].read_text() + "\n\n" + npa.build_user_brief(case)
    t0 = time.time()
    err, text, lat = None, "", None
    if mode == "mock":
        text, lat = mock_text(system, case), 0.0
    else:
        try:
            r = npa.call_agy(full, model=model)
            text, lat = r["text"], r.get("latency_s") or (time.time() - t0)
        except Exception as e:  # recorded, never silently dropped
            err = str(e)
    return {
        "case_id": case["id"], "class": case.get("class"), "system": system, "run": run,
        "model": model if mode != "mock" else "mock", "architecture": "single-call",
        "stage1_raw": text, "stage1_out": npa.adapt_b5_freeform(text, case) if text else {},
        "stage1_latency_s": lat, "stage1_error": err, "stage1_chars": len(text),
        "solver1_raw": text, "stage2_out": None,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(DEFAULT_CASES))
    ap.add_argument("--classes", default="CLEAR_TASK,COMPOSITE_TASK")
    ap.add_argument("--systems", default="B5,PT,PTT")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--mode", choices=["mock", "agy"], default="mock")
    ap.add_argument("--model", default="gemini-4-hydrogen-high")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0, help="first N cases (smoke only)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()

    classes = {c for c in a.classes.split(",") if c}
    cases = [c for c in json.loads(Path(a.cases).read_text()) if c.get("class") in classes]
    if a.limit:
        cases = cases[: a.limit]
    systems = [s for s in a.systems.split(",") if s]
    for s in systems:
        if s not in PROMPTS:
            raise SystemExit(f"unknown system {s}")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "prompt_sha.txt").write_text("".join(
        f"{hashlib.sha256(PROMPTS[s].read_bytes()).hexdigest()}  {PROMPTS[s].relative_to(REPO)}\n" for s in systems))
    rng = random.Random(a.seed)
    jobs = []
    for c in cases:
        for run in range(1, a.runs + 1):
            order = systems[:]
            rng.shuffle(order)
            jobs += [{"case": c, "system": s, "run": run} for s in order]
    print(json.dumps({"phase": "eval", "jobs": len(jobs), "cases": len(cases), "mode": a.mode, "model": a.model}), flush=True)
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        rows = [f.result() for f in as_completed([ex.submit(run_one, j, a.mode, a.model) for j in jobs])]
    rows.sort(key=lambda r: (r["case_id"], r["run"], r["system"]))
    (out / "raw_outputs.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    (out / "cases_used.json").write_text(json.dumps([c["id"] for c in cases], indent=1))
    print(json.dumps({"done": True, "rows": len(rows), "errors": sum(bool(r["stage1_error"]) for r in rows)}))


if __name__ == "__main__":
    main()
