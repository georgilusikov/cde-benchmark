#!/usr/bin/env python3
"""PT-5: B5 vs RD (one readiness field, defined) vs TF (two fields: READINESS + ACTION), on gold v2.
  python3 pt5/run.py --mode agy --model gemini-4-hydrogen-high --runs 3 --out pt5/results/heldout_task_v2
"""
import importlib.util
import sys
from pathlib import Path

PT5 = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("pt1_run", PT5.parent / "pt1" / "run.py")
pt1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pt1)
pt1.PROMPTS = {s: PT5 / "prompts" / f"{s.lower()}.md" for s in ("B5", "RD", "TF")}

if __name__ == "__main__":
    if not any(a.startswith("--systems") for a in sys.argv):
        sys.argv += ["--systems", "B5,RD,TF"]
    if not any(a.startswith("--cases") for a in sys.argv):
        sys.argv += ["--cases", str(PT5 / "gold" / "heldout_task_v2.json")]
    pt1.main()
