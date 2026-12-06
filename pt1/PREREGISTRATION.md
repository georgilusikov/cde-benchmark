# PT-1 — Proof tests and term disambiguation on top of B5

Frozen before any evaluator call. Source of the ideas: the "Proof asks" table and the Goal rule of the 100x-engineer-skill prompt step (`skills/100x/references/prompt.md`, DeadInternetStudios/100x-engineer-skill@main, read 2026-12-06). No text copied beyond paraphrase.

## Question

Does adding (a) proof tests (every test names a planted fault it must catch, plus a clean control) and (b) term disambiguation to the frozen B5 prompt make Requirements Finder tests stronger without losing requirement recall or adding unsupported requirements?

Prior evidence (FINAL_DECISION.md): adding perspectives/axes to B5 (B6-B10) never raised recall and twice added unsupported confirmed claims. PT changes only how tests are written; PTT also raises the resolution of the given brief (the one direction the research supports). Expected: PT improves test metrics at ceiling recall; PTT risk = invented requirements from term lists.

## Systems (single call each, same evaluator)

- `B5` — `pt1/prompts/b5.md`, byte-identical copy of `npa1/prompts/b5.md`.
- `PT` — B5 + one proof-tests paragraph (`pt1/prompts/pt.md`).
- `PTT` — PT + one term-disambiguation paragraph (`pt1/prompts/pt_terms.md`).

## Data

`npa1/heldout/cases.json`, classes CLEAR_TASK + COMPOSITE_TASK only (30 cases; every one has gold requirements and gold tests). PROBLEM classes are excluded: B5 alone cannot route them, which NPA handles upstream. The set was used once for B5 vs NPA; it was never used to tune any PT text. Runs: 3 per case per system (270 solver calls). Order shuffled per case/run, seed 42.

## Models (Antigravity CLI)

- Evaluator: `gemini-4-hydrogen-high` (default AGY executor, D204).
- Judges: `gemini-4-neon-medium` for both the frozen NPA-1 semantic judge (`npa1/prompts/judge.md`, unchanged) and the new test judge (`pt1/prompts/judge_tests.md`). Judge model differs from the evaluator.
If either model is missing from `agy models`, stop and record it; do not substitute silently.

## Metrics

From the frozen NPA-1 judge: `requirement_recall`, `unsupported_confirmed_rate`, `readiness_correct` (reported only; weak per NPA-1).
From the new test judge (exploratory, uncalibrated): `falsifiable_rate` = falsifiable tests / agent tests; `control_rate` = share of outputs with a clean control; `gold_test_recall`; `unsupported_test_rate`.
Cost: mean output chars, median latency.
Per-case means over runs; deltas are paired over cases with a 2000-sample case bootstrap (seed 7).

## Gates (in `pt1/score.py`, frozen)

A candidate passes iff at least one BENEFIT gate and every HARM gate pass.
- BENEFIT: falsifiable_rate Δ ≥ +0.15; control_rate Δ ≥ +0.30; gold_test_recall Δ ≥ +0.05.
- HARM: requirement_recall Δ ≥ −0.02; gold_test_recall Δ ≥ −0.02; unsupported_confirmed_rate Δ ≤ +0.01; unsupported_test_rate Δ ≤ +0.02; chars ratio ≤ 1.6; latency ratio ≤ 1.6.
- Terms block is adopted only if `PTT_over_PT` passes: requirement_recall Δ ≥ +0.02 or unsupported_confirmed_rate Δ ≤ −0.01 vs PT, with every HARM gate vs PT.

## Integrity

- No prompt, judge, gate or case edit after the first evaluator call; an infrastructure bug means a new run directory and a full rerun.
- Solver or judge errors are retried at most once per row and listed in the report; missing rows count as missing, not as zero.
- Because the test judge is uncalibrated, the lead hand-labels a random 15 test judgments (seed 11) and reports agreement before any adoption. Agreement < 80% on `control_present` or on falsifiable_count within ±1 turns the result into NOT SHOWN.

## Decision

Adopt into agent-system `skills/requirements/SKILL.md` only the block(s) that pass, worded as tested. Otherwise record the result here and change nothing.
