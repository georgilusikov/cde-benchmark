# PT-2 — Outcome/output split and negative requirements on top of B5

Frozen before any PT-2 evaluator call. Requested by the owner on 2026-12-06 ("what else is missing in requirements, e.g. output vs outcome; run extra runs in parallel"). Runs in parallel with PT-1 on the same machine and evaluator.

## Question

Does either of two one-paragraph additions to the frozen B5 prompt raise requirement recall or lower unsupported confirmed claims without harming tests, length or latency?

- `OUT` — B5 + outcome/output split (`pt2/prompts/out.md`): name OUTPUT vs OUTCOME, tie each requirement to the outcome or an explicit MUST, move untied ones to NON-BLOCKING. Hypothesis: fewer unsupported confirmed claims at equal recall.
- `NEG` — B5 + negative requirements (`pt2/prompts/neg.md`): what the object must never do, only where reachable. Hypothesis: higher recall on gold "must not" requirements; risk: invented requirements.

`pt2/prompts/b5.md` is byte-identical to `npa1/prompts/b5.md`.

## Data, models, metrics

Same as PT-1 (`pt1/PREREGISTRATION.md`): `npa1/heldout/cases.json` CLEAR_TASK + COMPOSITE_TASK (30 cases), 3 runs, seed 42; evaluator `gemini-4-hydrogen-high`; judges `gemini-4-neon-medium` (frozen NPA-1 semantic judge and `pt1/prompts/judge_tests.md`, both unchanged). PT-2 runs only OUT and NEG (180 calls). Baseline B5 rows (raw, semantic and test judgments) are copied from `pt1/results/heldout_task_v1` into `pt2/results/heldout_task_v1/combined/`; they come from the same evaluator, prompt, cases and judges, run the same evening. This saves 90 calls on a flaky backend; the cost is a time-of-run confound, stated here.

## Gates (`pt2/score.py`, reusing `pt1/score.py`)

A candidate passes iff at least one BENEFIT gate and every HARM gate pass (deltas vs B5, paired case bootstrap, seed 7).
- BENEFIT: requirement_recall Δ ≥ +0.02; unsupported_confirmed_rate Δ ≤ −0.01; gold_test_recall Δ ≥ +0.05.
- HARM (unchanged from PT-1): requirement_recall Δ ≥ −0.02; gold_test_recall Δ ≥ −0.02; unsupported_confirmed_rate Δ ≤ +0.01; unsupported_test_rate Δ ≤ +0.02; chars ratio ≤ 1.6; latency ratio ≤ 1.6.

Note: PT-1 found recall near ceiling for B5 in NPA-1 held-out; a recall BENEFIT may be unreachable, so OUT's realistic path is the unsupported gate.

## Integrity

As PT-1: no prompt, judge, gate or case edit after the first evaluator call; each errored row retried at most once and listed in `RETRIES.md`; missing rows count as missing. Agy start failures ("empty conversation id", seen at ~25–50% in smoke) are errors like any other.

## Decision

A passing block is proposed for `skills/requirements/SKILL.md` worded as tested; adoption is the owner's call. Otherwise record the result and change nothing.
