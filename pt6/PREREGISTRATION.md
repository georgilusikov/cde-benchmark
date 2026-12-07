# PT-6 — System operator (supersystem / subsystem / time) step on top of the current /requirements

Frozen before any PT-6 evaluator call. Owner, 2026-12-07 (on the /requirements summary): "It does not write out supersystems and subsystems, like the TRIZ system operator." Coordinator brief: add hard cases whose defect sits in the supersystem, compare three arms, adopt only if the step beats a same-length placebo with a CI that excludes zero, and check no regression on gold v2.

History this must respect: B7 (`experiment/requirements-axes`) tested a supersystem/subsystem axis on top of B5 and was rejected: no recall gain (B5 at ceiling on those cases) and one invented external constraint. PT-1..PT-5 showed that any added paragraph shifts metrics a little, so a placebo arm is required.

## Systems (one fresh run per dataset, same seed shuffling)

- `B5N` — the current /requirements (agent-system PR 25): frozen B5 (`pt5/prompts/b5.md`) + NEG paragraph (`pt4/prompts/neg.md`) + readiness definition (`pt5/prompts/rd.md`). File `pt6/prompts/b5n.md`.
- `SO` — B5N + one paragraph: system operator (supersystem incl. neighbouring systems, users, environment; subsystem limits; before/during/after in time), with "report a confirmed failure only where a supplied fact contradicts the object; do not invent". 765 chars, 128 words.
- `PL` — B5N + a neutral answer-form paragraph with no requirement content. 735 chars, 134 words.

## Data

- `pt6/gold/supersystem_cases.json` — 14 new cases written for PT-6: 10 defect cases (COMPOSITE_TASK, gold FAIL/BLOCKED) where the object is locally correct and the material failure appears only when a supplied fact about the supersystem (neighbour system sharing a resource, user group, legal/physical environment, downstream consumer) or a later state (launch, renewal, season) is cross-checked; 4 clean controls (CLEAR_TASK, gold PASS/READY) with the same kind of supersystem facts that do not conflict. Gold lists only what the brief entails; entailment audited by an independent read-only pass before the freeze.
- `pt5/gold/heldout_task_v2.json` — 30 held-out TASK cases, gold v2 (regression check).

## Models and runs

Evaluator `gemini-4-hydrogen-high` via agy, 3 runs/system/case. Judge: NPA-1 semantic judge (`npa1/prompts/judge.md`, unchanged) on `gemini-4-neon-medium`. agy fails ~16% of calls at start ("empty conversation id"): every errored or empty row (solver or judge) is retried exactly once (`pt6/retry.py`, logged in `RETRIES.md`); still-empty rows are dropped as missing, not scored 0.

## Metrics

Per row from the judge: `requirement_recall`, `unsupported_confirmed_rate`, `readiness_correct`. Case means over runs, then mean over cases; paired bootstrap over cases (2000 resamples, seed 7) for 95% CI of deltas (`pt1/score.py`).

## Decision (`pt6/score.py`)

Adopt the SO step into /requirements iff all three hold:

1. Benefit, specific to content: on the supersystem set, SO − PL `requirement_recall` Δ > 0 with the 95% CI lower bound > 0.
2. No harm on the supersystem set vs PL: `unsupported_confirmed_rate` Δ ≤ +0.01 and `readiness_correct` Δ ≥ −0.05.
3. No regression on gold v2, SO vs B5N: `requirement_recall` Δ ≥ −0.02, `unsupported_confirmed_rate` Δ ≤ +0.01, `readiness_correct` Δ ≥ −0.05, mean output chars ratio ≤ 1.25.

Also reported, not gating: B5N's headroom on the new set (if B5N already solves it, the set does not discriminate and the result is "no evidence either way"), SO vs B5N and PL vs B5N on both sets, and per-case recall.

Known limits: 14 cases written by the same lead that wrote the arm; LLM judge; one evaluator model.

## Gold audit before freeze (2026-12-07)

Independent read-only entailment pass (haiku reader) on all 14 cases: every planted failure entailed, no arithmetic errors, no defect entailed in the clean controls. Applied before freeze: dropped five non-entailed or process-only requirements (def_02/03/05/06/09 second requirement; def_05's "update takes longer than renewal" was false: 6 weeks < 60 days); def_03 failure no longer says which caller gets 429; drone plans stated as one-way with recharge at each end; clean_03 states that the SLA bot sets the escalation flag. Reader flagged def_06/07/09/10 as easy (facts sit side by side); kept as is and B5N headroom is reported.
