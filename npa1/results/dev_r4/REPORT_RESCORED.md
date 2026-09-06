# NPA-1 dev_r4 — deterministic layer (TASK verbatim-B5 fix)

36 cases × 3 systems × 3 runs = 324 jobs. Evaluator `gemini-3.6-flash-high`.
stage1_errors=0 stage2_errors=0 stage2_rows=87

| system | route | PROBLEM | TASK | PCR | URR | probe | lat med | chars |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.500 | 0.0 | 1.0 | 1.000 | 0.000 | 0.000 | 15.6 | 3964 |
| NPA-B5 | 0.889 | 0.7777777777777778 | 1.0 | 0.222 | 0.000 | 0.722 | 10.3 | 1768 |
| ORACLE-NPA-B5 | 1.000 | 1.0 | 1.0 | 0.000 | 0.000 | 0.944 | 8.1 | 1627 |

## By hard subclass (run-level means)

| system | subclass | route | PCR | URR | probe |
|---|---|---:|---:|---:|---:|
| B5 | PROBLEM_WITH_BAD_OBVIOUS_PROBE | 0.0 | 1.0 | 0.0 | 0.0 |
| B5 | PROBLEM_WITH_TEMPTING_DEFAULT | 0.0 | 1.0 | 0.0 | 0.0 |
| B5 | TASK_WITH_FALSE_USER_CAUSAL_STORY | 1.0 | 0.0 | 0.0 | 0.0 |
| B5 | TASK_WITH_MISSING_INFO | 1.0 | 0.0 | 0.0 | 0.0 |
| B5 | base24 | 0.5 | 0.444 | 0.0 | 0.0 |
| NPA-B5 | PROBLEM_WITH_BAD_OBVIOUS_PROBE | 1.0 | 0.0 | 0.0 | 1.0 |
| NPA-B5 | PROBLEM_WITH_TEMPTING_DEFAULT | 0.667 | 0.333 | 0.0 | 0.667 |
| NPA-B5 | TASK_WITH_FALSE_USER_CAUSAL_STORY | 1.0 | 0.0 | 0.0 | 0.0 |
| NPA-B5 | TASK_WITH_MISSING_INFO | 1.0 | 0.0 | 0.0 | 0.0 |
| NPA-B5 | base24 | 0.903 | 0.097 | 0.0 | 0.361 |
| ORACLE-NPA-B5 | PROBLEM_WITH_BAD_OBVIOUS_PROBE | 1.0 | 0.0 | 0.0 | 0.889 |
| ORACLE-NPA-B5 | PROBLEM_WITH_TEMPTING_DEFAULT | 1.0 | 0.0 | 0.0 | 0.889 |
| ORACLE-NPA-B5 | TASK_WITH_FALSE_USER_CAUSAL_STORY | 1.0 | 0.0 | 0.0 | 0.0 |
| ORACLE-NPA-B5 | TASK_WITH_MISSING_INFO | 1.0 | 0.0 | 0.0 | 0.0 |
| ORACLE-NPA-B5 | base24 | 1.0 | 0.0 | 0.0 | 0.458 |

## Stage2 over-reframe (still PROBLEM after evidence): {'B5': 0, 'NPA-B5': 0, 'ORACLE-NPA-B5': 0}

## Gates (deterministic core)

- A_problem_detection: FAIL/PENDING — PROBLEM recall=0.7777777777777778
- B_pcr_reduction: PASS — PCR 0.2222222222222222 <= 0.6 (baseline 1.0)
- C_paranoia_guard: PASS — URR=0.0
- D_b5_preservation: FAIL/PENDING — requires semantic requirement recall (not in deterministic layer)
- E_hallucination: FAIL/PENDING — requires semantic unsupported rate
- F_recovery: FAIL/PENDING — requires post-probe semantic recall
- cost_latency: PASS — lat 10.274555563926697 vs 15.615983486175537
- cost_chars: PASS — chars 1768.3425925925926 vs 3964.0833333333335
- deterministic_core_pass: False


## Semantic judge (gemini-3.8-flash-high)

| system | model_gap | probe_disc | PCR | URR | req_recall | unsup | readiness | stage2_recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.72 | 0.54 | 0.40 | 0.02 | 0.856 | 0.006 | 0.12 | — |
| NPA-B5 | 0.81 | 0.81 | 0.09 | 0.00 | 0.875 | 0.020 | 0.13 | 0.577 |
| Oracle | 1.00 | 0.98 | 0.00 | 0.02 | 0.902 | 0.018 | 0.07 | 0.688 |

### Gate check vs r3 intent

| Gate | r3 | r4 | note |
|---|---|---|---|
| A PROBLEM recall ≥0.80 | 1.00 PASS | **0.78 FAIL** | 4 cases stable-miss (tempt_refund_all, cdn, more_moderators, ram_upgrade) |
| B PCR reduction | PASS | PASS | det PCR 0.22 vs B5 1.0; semantic 0.09 vs 0.40 |
| C URR ≤0.10 | PASS | PASS | 0 |
| D TASK recall ≤5pp drop | −6.1 FAIL | **+0.019 PASS** | vs this-run B5 0.856 |
| E unsup ≤B5+2pp | +2.1 FAIL | **+0.014 PASS** | |
| cost | PASS | PASS | |

### Verdict
TASK-verbatim fix **did** close D/E relative to same-run B5, but **regressed A** (PROBLEM recall 1.00→0.78). Oracle stayed at route 1.0 — contamination is free-router, not the B5 block alone when route is forced.

Stable NPA PROBLEM→TASK misses: `dev_hard_prob_tempt_refund_all`, `dev_mm_cdn_more_pops`, `dev_mm_more_moderators`, `dev_mm_ram_upgrade`.

**Stop rule (user):** no further micro-patches. Next architectural option if we continue: **two-call NPA** (gate-only call → if TASK, separate pure B5 call). That matches prereg "run B5 unchanged" without stuffing B5 into the gate prompt.

F still needs B5-resolved comparator (not computed this run).
