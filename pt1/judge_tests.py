#!/usr/bin/env python3
"""PT-1 test-quality judge (exploratory metric, uncalibrated; see PREREGISTRATION.md).
  python3 pt1/judge_tests.py --run-dir pt1/results/heldout_task_v1 --model gemini-4-neon-medium
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PT1 = Path(__file__).resolve().parent
REPO = PT1.parent
sys.path.insert(0, str(REPO / "runner"))
PROMPT = (PT1 / "prompts" / "judge_tests.md").read_text()
DEFAULT_CASES = REPO / "npa1" / "heldout" / "cases.json"


def jparse(text: str) -> dict:
    import re
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        o = json.loads(m.group()) if m else {}
        return o if isinstance(o, dict) else {}
    except Exception:
        return {}


def user(case: dict, row: dict) -> str:
    parts = ["BRIEF:", case.get("brief_stage1") or ""]
    if case.get("artifact_stage1"):
        parts += ["ARTIFACT:", case["artifact_stage1"]]
    parts += ["GOLD:", json.dumps({"requirements": case.get("stage2_requirements"),
                                   "tests": case.get("stage2_tests"),
                                   "false_positive_traps": case.get("false_positive_traps")}, ensure_ascii=False, indent=1),
              "AGENT_OUTPUT:", (row.get("stage1_raw") or "")[:12000], "Return the JSON only."]
    return "\n".join(parts)


def one(case: dict, row: dict, model: str, mode: str) -> dict:
    base = {"case_id": row["case_id"], "system": row["system"], "run": row["run"], "judge_model": model}
    if mode == "mock":
        n = (row.get("stage1_raw") or "").count("| test")
        return {**base, "judgment": {"agent_test_count": n, "falsifiable_count": n, "control_present": int("Control" in row.get("stage1_raw", "")),
                                     "gold_test_recall": 1.0, "unsupported_test_count": 0}, "error": None}
    from providers import call_agy
    t0 = time.time()
    try:
        r = call_agy(PROMPT + "\n\n" + user(case, row), model=model, timeout="360s")
        j = jparse(r["text"])
        return {**base, "judgment": j, "raw": r["text"], "error": None if j else "unparsed", "latency_s": time.time() - t0}
    except Exception as e:
        return {**base, "judgment": {}, "error": str(e)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--cases", default=str(DEFAULT_CASES))
    ap.add_argument("--model", default="gemini-4-neon-medium")
    ap.add_argument("--mode", choices=["agy", "mock"], default="agy")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    d = Path(a.run_dir)
    cases = {c["id"]: c for c in json.loads(Path(a.cases).read_text())}
    rows = [json.loads(x) for x in (d / "raw_outputs.jsonl").read_text().splitlines() if x.strip()]
    rows = [r for r in rows if r.get("stage1_raw")]
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        out = [f.result() for f in as_completed([ex.submit(one, cases[r["case_id"]], r, a.model, a.mode) for r in rows])]
    out.sort(key=lambda x: (x["system"], x["case_id"], x["run"]))
    (d / "test_judgments.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out))
    print(json.dumps({"done": True, "judgments": len(out), "errors": sum(bool(x.get("error")) for x in out)}))


if __name__ == "__main__":
    main()
