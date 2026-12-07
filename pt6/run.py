#!/usr/bin/env python3
"""PT-6: B5N (current /requirements = B5 + NEG + RD) vs SO (B5N + system operator) vs PL (B5N + same-length neutral paragraph).
  python3 pt6/run.py --mode agy --model gemini-4-hydrogen-high --runs 3 --cases pt6/gold/supersystem_cases.json --out pt6/results/supersystem
  python3 pt6/run.py --mode agy --model gemini-4-hydrogen-high --runs 3 --cases pt5/gold/heldout_task_v2.json --out pt6/results/heldout_task_v2
"""
import importlib.util
import sys
from pathlib import Path

PT6 = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("pt1_run", PT6.parent / "pt1" / "run.py")
pt1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pt1)
pt1.PROMPTS = {s: PT6 / "prompts" / f"{s.lower()}.md" for s in ("B5N", "SO", "PL")}

if __name__ == "__main__":
    if not any(a.startswith("--systems") for a in sys.argv):
        sys.argv += ["--systems", "B5N,SO,PL"]
    pt1.main()
