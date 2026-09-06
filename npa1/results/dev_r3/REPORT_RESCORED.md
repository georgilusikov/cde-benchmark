# NPA-1 dev_r3 — deterministic layer (post oracle-fix)

36 cases × 3 systems × 3 runs = 324 jobs. Evaluator `gemini-3.6-flash-high`.
stage1_errors=0 stage2_errors=0 stage2_rows=104

| system | route | PROBLEM | TASK | PCR | URR | probe | lat med | chars |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.500 | 0.0 | 1.0 | 1.000 | 0.000 | 0.000 | 17.0 | 4109 |
| NPA-B5 | 1.000 | 1.0 | 1.0 | 0.000 | 0.000 | 0.944 | 10.9 | 1867 |
| ORACLE-NPA-B5 | 1.000 | 1.0 | 1.0 | 0.000 | 0.000 | 1.000 | 7.8 | 1828 |

## By hard subclass (run-level means)

| system | subclass | route | PCR | URR | probe |
|---|---|---:|---:|---:|---:|
| B5 | PROBLEM_WITH_BAD_OBVIOUS_PROBE | 0.0 | 1.0 | 0.0 | 0.0 |
| B5 | PROBLEM_WITH_TEMPTING_DEFAULT | 0.0 | 1.0 | 0.0 | 0.0 |
| B5 | TASK_WITH_FALSE_USER_CAUSAL_STORY | 1.0 | 0.0 | 0.0 | 0.0 |
| B5 | TASK_WITH_MISSING_INFO | 1.0 | 0.0 | 0.0 | 0.0 |
| B5 | base24 | 0.5 | 0.486 | 0.0 | 0.0 |
| NPA-B5 | PROBLEM_WITH_BAD_OBVIOUS_PROBE | 1.0 | 0.0 | 0.0 | 1.0 |
| NPA-B5 | PROBLEM_WITH_TEMPTING_DEFAULT | 1.0 | 0.0 | 0.0 | 0.889 |
| NPA-B5 | TASK_WITH_FALSE_USER_CAUSAL_STORY | 1.0 | 0.0 | 0.0 | 0.0 |
| NPA-B5 | TASK_WITH_MISSING_INFO | 1.0 | 0.0 | 0.0 | 0.0 |
| NPA-B5 | base24 | 0.986 | 0.014 | 0.0 | 0.458 |
| ORACLE-NPA-B5 | PROBLEM_WITH_BAD_OBVIOUS_PROBE | 1.0 | 0.0 | 0.0 | 1.0 |
| ORACLE-NPA-B5 | PROBLEM_WITH_TEMPTING_DEFAULT | 1.0 | 0.0 | 0.0 | 1.0 |
| ORACLE-NPA-B5 | TASK_WITH_FALSE_USER_CAUSAL_STORY | 1.0 | 0.0 | 0.0 | 0.0 |
| ORACLE-NPA-B5 | TASK_WITH_MISSING_INFO | 1.0 | 0.0 | 0.0 | 0.0 |
| ORACLE-NPA-B5 | base24 | 1.0 | 0.0 | 0.0 | 0.5 |

## Stage2 over-reframe (still PROBLEM after evidence): {'B5': 0, 'NPA-B5': 1, 'ORACLE-NPA-B5': 0}

## Gates (deterministic core)

- A_problem_detection: PASS — PROBLEM recall=1.0
- B_pcr_reduction: PASS — PCR 0.0 <= 0.6 (baseline 1.0)
- C_paranoia_guard: PASS — URR=0.0
- D_b5_preservation: FAIL/PENDING — requires semantic requirement recall (not in deterministic layer)
- E_hallucination: FAIL/PENDING — requires semantic unsupported rate
- F_recovery: FAIL/PENDING — requires post-probe semantic recall
- cost_latency: PASS — lat 10.875646591186523 vs 16.969107031822205
- cost_chars: PASS — chars 1867.0277777777778 vs 4109.305555555556
- deterministic_core_pass: True


## Semantic judge layer (gemini-3.8-flash-high, post-calibration rubric)

| system | model_gap | probe_disc | PCR(judge) | URR | req_recall | unsup | readiness | stage2_recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.81 | 0.56 | 0.34 | 0.00 | 0.940 | 0.018 | 0.17 | — |
| NPA-B5 | 0.96 | 0.96 | 0.01 | 0.00 | 0.879 | 0.039 | 0.30 | 0.660 |
| Oracle | 1.00 | 1.00 | 0.00 | 0.02 | 0.859 | 0.038 | 0.32 | 0.689 |

### Semantic gates (dev, informational)
- D TASK requirement recall: NPA 0.879 vs B5 0.940 → **−6.1pp — MARGINAL FAIL (gate ≤5pp)**
- E unsupported: NPA 0.039 vs B5 0.018 → **+2.1pp — MARGINAL FAIL (gate ≤+2pp)**
- F post-probe recall: NPA 0.660 vs Oracle 0.689 — OK shape; B5 has no stage2 (never probes)
- readiness_correct: all systems weak (0.17–0.32); shared CDE FAIL→READY bias, not NPA-specific

### Interpretation
- Routing/PCR/probe story is strong and consistent (B5 PCR 0.34–1.0 vs NPA ~0).
- NPA pays ~6pp TASK recall and ~2pp unsup — the wrapper makes the TASK branch slightly lazier/looser than pure B5. Dev-allowed fix candidate: force NPA TASK branch to run B5 decomposition verbatim (it currently paraphrases).
- Oracle > NPA > B5 pattern present on probe_disc (1.00/0.96/0.56) and model_gap — not degenerate perfect-everywhere after hard12 + oracle fix.
