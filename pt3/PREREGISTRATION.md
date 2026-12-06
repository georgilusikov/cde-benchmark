# PT-3 — Readiness definition and gold entailment audit

(Named PT-3 because a parallel PT-2, outcome/output and negative requirements, was preregistered first on this branch.)

Frozen before any evaluator call. Motivated by a re-read of `npa1/results/heldout_v1` (B5 arm, COMPOSITE_TASK, 45 outputs):
- 44/45 say `DEFECT STATUS: FAIL` with `DECISION READINESS: READY`; gold says BLOCKED, so judge readiness_correct is 0.10. B5 never defines readiness, and the owner's own use of the skill reads READY as "ready to decide" (e.g. agent-system `audit/2026-11-30-skills-lessons-requirements.md`: FAIL + READY). Hypothesis: a definition problem, not a reasoning problem.
- B5 composite recall 0.77: the missed gold item is usually an extra robustness rule ("fail closed when clause_id is absent", "reject zero points_possible", "sorted labels") that the brief does not state. Hypothesis: part of the gold is not entailed, so tuning prompts to it would teach invention (the B7/B8/B10 failure).

## A. RD (readiness defined)

- Systems: `B5` (`pt1/prompts/b5.md`) vs `RD` = B5 + one readiness-definition paragraph (`pt3/prompts/rd.md`, action semantics matching the NPA-1 judge).
- Data, models, runs, seed: as PT-1 (30 TASK cases, `gemini-4-hydrogen-high`, 3 runs, NPA-1 semantic judge on `gemini-4-neon-medium`).
- Gates (`pt3/score.py`): BENEFIT composite readiness_correct ≥ 0.80 and Δ ≥ +0.50; HARM requirement_recall Δ ≥ −0.02, unsupported_confirmed_rate Δ ≤ +0.01, CLEAR share of BLOCKED Δ ≤ +0.10, chars ratio ≤ 1.2.
- Reading: a pass shows the low readiness score is definitional. Which meaning the agent-system skill uses is the owner's choice; either way the skill must define it.

## B. Gold entailment audit (exploratory)

- `pt3/gold_audit.py`: `gemini-4-neon-medium`, 3 runs, labels every gold requirement of the 30 TASK cases ENTAILED / REASONABLE_EXTRA / UNSUPPORTED; majority vote.
- The lead hand-checks every non-ENTAILED majority and the report lists both labels. No gold is edited in this repo state; a corrected gold set would be a new versioned file.
