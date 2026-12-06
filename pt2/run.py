#!/usr/bin/env python3
"""PT-2 solver: reuses the frozen PT-1 harness (pt1/run.py) with two new systems.
  python3 pt2/run.py --mode agy --model gemini-4-hydrogen-high --runs 3 --out pt2/results/heldout_task_v1
"""
import importlib.util
import sys
from pathlib import Path

PT2 = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("pt1_run", PT2.parent / "pt1" / "run.py")
pt1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pt1)
pt1.PROMPTS = {"B5": PT2 / "prompts" / "b5.md", "OUT": PT2 / "prompts" / "out.md", "NEG": PT2 / "prompts" / "neg.md"}

if __name__ == "__main__":
    if not any(a.startswith("--systems") for a in sys.argv):
        sys.argv += ["--systems", "OUT,NEG"]
    pt1.main()
