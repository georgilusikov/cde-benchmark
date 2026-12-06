#!/usr/bin/env python3
"""PT-4 scorer. Frozen in pt4/PREREGISTRATION.md before any agy call.
NEG is adopted iff (a) NEG vs CTRL unsupported_confirmed_rate delta <= -0.01 with the 95% CI upper bound < 0,
and (b) NEG passes every PT-1 HARM gate vs B5 from this same run.
  python3 pt4/score.py --run-dir pt4/results/heldout_task_v1
"""
import importlib.util
import json
from pathlib import Path
import argparse

_spec = importlib.util.spec_from_file_location("pt1_score", Path(__file__).resolve().parent.parent / "pt1" / "score.py")
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    d = Path(ap.parse_args().run_dir)
    rows = s.per_row(d)
    res = {}
    for a, b in (("B5", "CTRL"), ("B5", "NEG"), ("CTRL", "NEG")):
        res[f"{b}_vs_{a}"] = {m: dict(zip(("delta", "lo", "hi"), s.boot(s.case_means(rows, a, m), s.case_means(rows, b, m))))
                              for m in ("requirement_recall", "unsupported_confirmed_rate", "gold_test_recall", "unsupported_test_rate")}
    u = res["NEG_vs_CTRL"]["unsupported_confirmed_rate"]
    specific = u["delta"] is not None and u["delta"] <= -0.01 and u["hi"] < 0
    h = res["NEG_vs_B5"]
    harm = (h["requirement_recall"]["delta"] >= -0.02 and h["gold_test_recall"]["delta"] >= -0.02
            and h["unsupported_confirmed_rate"]["delta"] <= 0.01 and h["unsupported_test_rate"]["delta"] <= 0.02)
    res["NEG_specific_effect"] = specific
    res["NEG_no_harm_vs_B5"] = harm
    res["ADOPT_NEG"] = bool(specific and harm)
    (d / "score.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
