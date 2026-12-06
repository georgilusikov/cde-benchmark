# PT-5 — One defined readiness field vs two fields, on cleaned gold v2

Frozen before any PT-5 evaluator call. Owner, 2026-12-06: "check the two separate fields, then decide yourself; the gold was written by us, clean it as recommended."

## Gold v2 (`pt5/gold/heldout_task_v2.json`, built by `pt5/gold/make_v2.py`)

The 30 TASK cases of `npa1/heldout/cases.json` (v1 untouched). From the pt3 gold audit (neon, 3 runs, 19 non-ENTAILED majorities) plus lead hand review of all 19: requirements the brief does not entail move to `stage2_reasonable_extra` (not scored, and the judge is told not to count them as unsupported); gold tests that only check an extra move with them. One audit label was overruled (cursor pagination keyset position kept: required for "no duplicates or omissions"); two were rewritten to their entailed core (permit checksum, clause approval metadata); one was dropped (clinic email fallback: no email in the brief). 106 → 96 scored requirements; the v1 list stays in `stage2_requirements_v1`.

## Systems (one fresh run, same seed shuffling)

- `B5` — frozen B5.
- `RD` — B5 + one-field definition (`pt3/prompts/rd.md`, copied): READY / BLOCKED / NEEDS_EVIDENCE = what may happen to the object now.
- `TF` — B5 + two fields: DECISION READINESS = are the facts enough to decide; ACTION = PROCEED / FIX FIRST / GATHER EVIDENCE.

Evaluator `gemini-4-hydrogen-high`, 3 runs; NPA-1 semantic judge on `gemini-4-neon-medium` with the v2 cases. No test judge (not needed for this question). Errored rows retried once; still-empty rows dropped as missing.

## Decision (`pt5/score.py`)

- Action accuracy, deterministic: on COMPOSITE_TASK (gold BLOCKED, a confirmed defect) the "what may happen now" answer must be BLOCKED (B5/RD: DECISION READINESS; TF: ACTION = FIX FIRST). CLEAR_TASK has no gold readiness; its distribution is reported only.
- HARM vs B5 for each candidate: requirement_recall Δ ≥ −0.02, unsupported_confirmed_rate Δ ≤ +0.01, chars ratio ≤ 1.2.
- Choice: among candidates passing HARM, TF only if its composite action accuracy beats RD by ≥ 0.05; otherwise RD (one field is simpler). If neither passes, change nothing.
- Also reported for gold v2 itself: B5 recall on v1 (PT-1..3) vs v2 here, as the size of the gold correction.
