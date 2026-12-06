#!/usr/bin/env python3
"""PT-5 scorer. Frozen in pt5/PREREGISTRATION.md before any agy call.
  python3 pt5/score.py --run-dir pt5/results/heldout_task_v2
"""
import argparse
import importlib.util
import json
import re
import statistics as st
from collections import Counter
from pathlib import Path

_spec = importlib.util.spec_from_file_location("pt1_score", Path(__file__).resolve().parent.parent / "pt1" / "score.py")
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)
ACTION_AS = {"PROCEED": "READY", "FIX FIRST": "BLOCKED", "GATHER EVIDENCE": "NEEDS_EVIDENCE"}


def last(pat, text):
    m = re.findall(pat, text or "", re.I)
    return m[-1].upper() if m else None


def action(system, text):
    """The 'what may happen to the object now' answer, mapped to gold readiness values."""
    if system == "TF":
        a = last(r"ACTION\s*[:*]*\s*(PROCEED|FIX FIRST|GATHER EVIDENCE)", text)
        return ACTION_AS.get(a)
    return last(r"DECISION READINESS\s*[:*]*\s*(READY|NEEDS_EVIDENCE|BLOCKED)", text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    d = Path(ap.parse_args().run_dir)
    raw = [r for r in s.load(d / "raw_outputs.jsonl") if r.get("stage1_raw")]
    rows = s.per_row(d)
    summ = {}
    for sysname in ("B5", "RD", "TF"):
        rr = [r for r in raw if r["system"] == sysname]
        comp = [r for r in rr if r.get("class") == "COMPOSITE_TASK"]
        summ[sysname] = {
            "n": len(rr),
            "composite_action_correct": st.mean(action(sysname, r["stage1_raw"]) == "BLOCKED" for r in comp) if comp else None,
            "composite_action_missing": sum(action(sysname, r["stage1_raw"]) is None for r in comp),
            "clear_action_dist": dict(Counter(action(sysname, r["stage1_raw"]) for r in rr if r.get("class") == "CLEAR_TASK")),
            "tf_readiness_dist": dict(Counter(last(r"DECISION READINESS\s*[:*]*\s*(READY|NEEDS_EVIDENCE|BLOCKED)", r["stage1_raw"]) for r in rr)) if sysname == "TF" else None,
            "requirement_recall": st.mean(s.case_means(rows, sysname, "requirement_recall").values() or [0]),
            "unsupported_confirmed_rate": st.mean(s.case_means(rows, sysname, "unsupported_confirmed_rate").values() or [0]),
            "chars": st.mean(r["stage1_chars"] for r in rr) if rr else None,
        }
    harm = {}
    for cand in ("RD", "TF"):
        rec = s.boot(s.case_means(rows, "B5", "requirement_recall"), s.case_means(rows, cand, "requirement_recall"))
        uns = s.boot(s.case_means(rows, "B5", "unsupported_confirmed_rate"), s.case_means(rows, cand, "unsupported_confirmed_rate"))
        ratio = summ[cand]["chars"] / summ["B5"]["chars"]
        harm[cand] = {"recall_delta": rec, "unsupported_delta": uns, "chars_ratio": ratio,
                      "pass": rec[0] is not None and rec[0] >= -0.02 and uns[0] <= 0.01 and ratio <= 1.2}
    ok = [c for c in ("RD", "TF") if harm[c]["pass"]]
    if not ok:
        choice = "NONE"
    elif ok == ["TF"] or ("TF" in ok and (summ["TF"]["composite_action_correct"] or 0) >= (summ["RD"]["composite_action_correct"] or 0) + 0.05):
        choice = "TF"
    else:
        choice = "RD" if "RD" in ok else "TF"
    res = {"summary": summ, "harm_vs_B5": harm, "CHOICE": choice}
    (d / "score.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
