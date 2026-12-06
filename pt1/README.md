# PT-1 — proof tests for Requirements Finder

See `PREREGISTRATION.md`. Run on a machine with the `agy` CLI:

```bash
python3 pt1/run.py --mode mock --limit 2 --out /tmp/pt1-smoke          # harness smoke, not evidence
python3 pt1/run.py --mode agy --model gemini-4-hydrogen-high --runs 3 --out pt1/results/heldout_task_v1
python3 npa1/runner/judge_semantic.py --run-dir pt1/results/heldout_task_v1 --cases npa1/heldout/cases.json --model gemini-4-neon-medium
python3 pt1/judge_tests.py --run-dir pt1/results/heldout_task_v1 --model gemini-4-neon-medium
python3 pt1/score.py --run-dir pt1/results/heldout_task_v1
```
