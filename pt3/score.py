#!/usr/bin/env python3
"""PT-3 scorer: does a one-line readiness definition fix B5's READY-on-FAIL, without harm?
  python3 pt3/score.py --run-dir pt3/results/heldout_task_v1
"""
import argparse
import importlib.util
import json
import re
import statistics as st
from collections import Counter
from pathlib import Path

PT3 = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pt1_score", PT3.parent / "pt1" / "score.py")
s1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s1)

# Frozen in pt3/PREREGISTRATION.md before any agy call.
BENEFIT_MIN_ABS, BENEFIT_MIN_DELTA = 0.80, 0.50
HARM = {"requirement_recall": ("min_delta", -0.02), "unsupported_confirmed_rate": ("max_delta", 0.01)}
CLEAR_BLOCKED_MAX_DELTA, CHARS_MAX_RATIO = 0.10, 1.2


def readiness(text):
    m = re.findall(r"DECISION READINESS\s*[:*]*\s*(READY|NEEDS_EVIDENCE|BLOCKED)", text or "", re.I)
    return m[-1].upper() if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    a = ap.parse_args()
    d = Path(a.run_dir)
    raw = s1.load(d / "raw_outputs.jsonl")
    rows = s1.per_row(d)
    comp = {r["case_id"] for r in raw if r.get("class") == "COMPOSITE_TASK"}
    out = {}
    for sysname in ("B5", "RD"):
        rr = [r for r in raw if r["system"] == sysname]
        dist = {cl: dict(Counter(readiness(r.get("stage1_raw")) for r in rr if r.get("class") == cl)) for cl in ("CLEAR_TASK", "COMPOSITE_TASK")}
        comp_ready = {c: v for c, v in s1.case_means(rows, sysname, "readiness_correct").items() if c in comp}
        clear_blocked = [readiness(r.get("stage1_raw")) == "BLOCKED" for r in rr if r.get("class") == "CLEAR_TASK"]
        out[sysname] = {
            "readiness_dist": dist,
            "composite_readiness_correct": st.mean(comp_ready.values()) if comp_ready else None,
            "clear_blocked_share": st.mean(clear_blocked) if clear_blocked else None,
            "requirement_recall": st.mean(s1.case_means(rows, sysname, "requirement_recall").values() or [0]),
            "unsupported_confirmed_rate": st.mean(s1.case_means(rows, sysname, "unsupported_confirmed_rate").values() or [0]),
            "chars": st.mean(r["stage1_chars"] for r in rr) if rr else None,
        }
    b, c = out["B5"], out["RD"]
    gates = {
        "benefit_readiness": c["composite_readiness_correct"] is not None and c["composite_readiness_correct"] >= BENEFIT_MIN_ABS
        and c["composite_readiness_correct"] - (b["composite_readiness_correct"] or 0) >= BENEFIT_MIN_DELTA,
        "clear_blocked": (c["clear_blocked_share"] or 0) - (b["clear_blocked_share"] or 0) <= CLEAR_BLOCKED_MAX_DELTA,
        "chars": b["chars"] and c["chars"] / b["chars"] <= CHARS_MAX_RATIO,
    }
    for m, (kind, thr) in HARM.items():
        dm, lo, hi = s1.boot(s1.case_means(rows, "B5", m), s1.case_means(rows, "RD", m))
        gates[m] = {"delta": dm, "ci95": [lo, hi], "pass": dm is not None and (dm >= thr if kind == "min_delta" else dm <= thr)}
    gates["ALL_PASS"] = all(v if isinstance(v, bool) else v["pass"] for v in gates.values())
    res = {"summary": out, "gates": gates}
    (d / "score.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps(res, indent=2, default=str))


if __name__ == "__main__":
    main()
