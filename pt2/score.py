#!/usr/bin/env python3
"""PT-2 scorer: frozen PT-1 scorer with PT-2 BENEFIT gates (HARM gates unchanged).
  python3 pt2/score.py --run-dir pt2/results/heldout_task_v1/combined
"""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("pt1_score", Path(__file__).resolve().parent.parent / "pt1" / "score.py")
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)
# Frozen in pt2/PREREGISTRATION.md before any PT-2 agy call.
s.BENEFIT = {
    "requirement_recall": ("min_delta", 0.02),
    "unsupported_confirmed_rate": ("max_delta", -0.01),
    "gold_test_recall": ("min_delta", 0.05),
}
if __name__ == "__main__":
    if not any(a.startswith("--candidates") for a in sys.argv):
        sys.argv += ["--candidates", "OUT,NEG"]
    s.main()
