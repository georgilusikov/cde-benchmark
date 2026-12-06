#!/usr/bin/env python3
"""PT-3 runner: B5 vs RD (readiness defined). Reuses pt1/run.py with an extended prompt table.
  python3 pt3/run.py --mode agy --model gemini-4-hydrogen-high --runs 3 --systems B5,RD --out pt3/results/heldout_task_v1
"""
import importlib.util
import sys
from pathlib import Path

PT3 = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pt1_run", PT3.parent / "pt1" / "run.py")
pt1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pt1)
pt1.PROMPTS = {**pt1.PROMPTS, "RD": PT3 / "prompts" / "rd.md"}

if __name__ == "__main__":
    if "--systems" not in sys.argv:
        sys.argv += ["--systems", "B5,RD"]
    pt1.main()
