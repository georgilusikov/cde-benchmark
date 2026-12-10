# CDE / What Matters — Criterion Discovery Engine benchmark

Reproducible, preregistered benchmark comparing B1 (strong structured prompt) with CDE v0.4. The benchmark is deliberately synthetic and adversarial: 5 domains, 20 artifacts (5 controls + 15 mutations), and a separate SPEC-mode requirement-discovery test.

## Status

The initial run answered only the **AUDIT** question. A follow-up SPEC / requirements-discovery run is now complete and its result is in `REPORT.md`: B1 13/15 stable coverage, enriched B1 10/15, CDE 10/15. The benchmark still does not prove the architecture; it is synthetic and LLM-judged. Dataset and gold are frozen before evaluator runs. `python runner/run.py --mode mock` is only a pipeline smoke test and MUST NOT be treated as evidence. `results/` stores raw outputs and scores.

## Quick start

```bash
python -m pytest -q
python runner/run.py --mode mock --systems B1,CDE-STANDARD,CDE-LIGHT --runs 3
python scorer/report.py --results results --out REPORT.md
```

For real runs, set `CDE_API_BASE`, `CDE_API_KEY`, and `CDE_MODEL`, then use `--mode api`. The runner randomizes system order per case/run, records prompts and metadata, and never sends gold to the evaluator. Judge calls are intentionally a separate explicit phase.

## Decision rule

See `preregistration.md`. No threshold is changed after observing results. The mock smoke run is excluded from the decision.

## Follow-up executable experiments

- [Requirements B5 counterexamples: export and calendar seams](experiments/socratic-seams-2026-12-10/README.md): 36 frozen model outputs, reference and mutant programs, and a deterministic replay scorer. Separate from the original CDE benchmark.
