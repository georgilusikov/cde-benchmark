#!/usr/bin/env python3
"""PT-6 scorer, frozen in pt6/PREREGISTRATION.md before any agy call.
  python3 pt6/score.py --ss pt6/results/supersystem --ho pt6/results/heldout_task_v2
"""
import argparse
import importlib.util
import json
import statistics as st
from pathlib import Path

_spec = importlib.util.spec_from_file_location("pt1_score", Path(__file__).resolve().parent.parent / "pt1" / "score.py")
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)
METRICS = ("requirement_recall", "unsupported_confirmed_rate", "readiness_correct")
SYSTEMS = ("B5N", "SO", "PL")


def block(d: Path) -> dict:
    rows = s.per_row(d)
    summ = {}
    for sy in SYSTEMS:
        summ[sy] = {"rows": sum(1 for k in rows if k[1] == sy),
                    "judged": sum(1 for k, v in rows.items() if k[1] == sy and v.get("requirement_recall") is not None
                                  or k[1] == sy and v.get("unsupported_confirmed_rate") is not None)}
        for m in METRICS:
            cm = s.case_means(rows, sy, m)
            summ[sy][m] = st.mean(cm.values()) if cm else None
        ch = [v["chars"] for k, v in rows.items() if k[1] == sy and v.get("chars")]
        summ[sy]["mean_chars"] = st.mean(ch) if ch else None
    comp = {}
    for a, b in (("B5N", "SO"), ("B5N", "PL"), ("PL", "SO")):
        comp[f"{b}_vs_{a}"] = {m: dict(zip(("delta", "lo", "hi"), s.boot(s.case_means(rows, a, m), s.case_means(rows, b, m))))
                               for m in METRICS}
    return {"summary": summ, "comparisons": comp, "per_case": {
        sy: {m: s.case_means(rows, sy, m) for m in METRICS} for sy in SYSTEMS}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ss", required=True)
    ap.add_argument("--ho", default="")
    a = ap.parse_args()
    res = {"supersystem": block(Path(a.ss))}
    c = res["supersystem"]["comparisons"]["SO_vs_PL"]
    r, u, rd = c["requirement_recall"], c["unsupported_confirmed_rate"], c["readiness_correct"]
    res["benefit_SO_beats_PL"] = bool(r["delta"] is not None and r["delta"] > 0 and r["lo"] > 0)
    res["ss_no_harm_vs_PL"] = bool(u["delta"] is not None and u["delta"] <= 0.01 and rd["delta"] is not None and rd["delta"] >= -0.05)
    if a.ho:
        res["heldout_v2"] = block(Path(a.ho))
        h = res["heldout_v2"]["comparisons"]["SO_vs_B5N"]
        sm = res["heldout_v2"]["summary"]
        ratio = sm["SO"]["mean_chars"] / sm["B5N"]["mean_chars"]
        res["heldout_chars_ratio_SO_B5N"] = ratio
        res["heldout_no_regression"] = bool(None not in (h["requirement_recall"]["delta"], h["unsupported_confirmed_rate"]["delta"], h["readiness_correct"]["delta"])
                                            and h["requirement_recall"]["delta"] >= -0.02 and h["unsupported_confirmed_rate"]["delta"] <= 0.01
                                            and h["readiness_correct"]["delta"] >= -0.05 and ratio <= 1.25)
    res["ADOPT_SO"] = bool(res["benefit_SO_beats_PL"] and res["ss_no_harm_vs_PL"] and res.get("heldout_no_regression", False))
    out = Path(a.ss).parent / "score.json"
    out.write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k not in ("supersystem", "heldout_v2")}, indent=2))
    for name in ("supersystem", "heldout_v2"):
        if name in res:
            print(name, json.dumps(res[name]["summary"], indent=1))
            print(json.dumps(res[name]["comparisons"], indent=1))


if __name__ == "__main__":
    main()
