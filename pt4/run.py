#!/usr/bin/env python3
"""PT-4 placebo control: B5 vs CTRL (neutral paragraph of NEG's length) vs NEG, one fresh run.
  python3 pt4/run.py --mode agy --model gemini-4-hydrogen-high --runs 3 --out pt4/results/heldout_task_v1
"""
import importlib.util
import sys
from pathlib import Path

PT4 = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("pt1_run", PT4.parent / "pt1" / "run.py")
pt1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pt1)
pt1.PROMPTS = {s: PT4 / "prompts" / f"{s.lower()}.md" for s in ("B5", "CTRL", "NEG")}

if __name__ == "__main__":
    if not any(a.startswith("--systems") for a in sys.argv):
        sys.argv += ["--systems", "B5,CTRL,NEG"]
    pt1.main()
