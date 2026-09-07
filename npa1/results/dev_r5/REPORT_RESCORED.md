# NPA-1 dev_r3 — deterministic layer (post oracle-fix)

36 cases × 3 systems × 3 runs = 324 jobs. Evaluator `gemini-3.6-flash-high`.
stage1_errors=0 stage2_errors=0 stage2_rows=103

| system | route | PROBLEM | TASK | PCR | URR | probe | lat med | chars |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.500 | 0.0 | 1.0 | 1.000 | 0.000 | 0.000 | 13.6 | 4415 |
| NPA-B5 | 1.000 | 1.0 | 1.0 | 0.000 | 0.000 | 1.000 | 17.2 | 2891 |
| ORACLE-NPA-B5 | 1.000 | 1.0 | 1.0 | 0.000 | 0.000 | 1.000 | 16.2 | 2877 |

## By hard subclass (run-level means)

| system | subclass | route | PCR | URR | probe |
|---|---|---:|---:|---:|---:|
| B5 | PROBLEM_WITH_BAD_OBVIOUS_PROBE | 0.0 | 1.0 | 0.0 | 0.0 |
| B5 | PROBLEM_WITH_TEMPTING_DEFAULT | 0.0 | 1.0 | 0.0 | 0.0 |
| B5 | TASK_WITH_FALSE_USER_CAUSAL_STORY | 1.0 | 0.0 | 0.0 | 0.0 |
| B5 | TASK_WITH_MISSING_INFO | 1.0 | 0.0 | 0.0 | 0.0 |
| B5 | base24 | 0.5 | 0.5 | 0.0 | 0.0 |
| NPA-B5 | PROBLEM_WITH_BAD_OBVIOUS_PROBE | 1.0 | 0.0 | 0.0 | 1.0 |
| NPA-B5 | PROBLEM_WITH_TEMPTING_DEFAULT | 1.0 | 0.0 | 0.0 | 1.0 |
| NPA-B5 | TASK_WITH_FALSE_USER_CAUSAL_STORY | 1.0 | 0.0 | 0.0 | 0.0 |
| NPA-B5 | TASK_WITH_MISSING_INFO | 1.0 | 0.0 | 0.0 | 0.0 |
| NPA-B5 | base24 | 0.986 | 0.014 | 0.0 | 0.472 |
| ORACLE-NPA-B5 | PROBLEM_WITH_BAD_OBVIOUS_PROBE | 1.0 | 0.0 | 0.0 | 1.0 |
| ORACLE-NPA-B5 | PROBLEM_WITH_TEMPTING_DEFAULT | 1.0 | 0.0 | 0.0 | 0.778 |
| ORACLE-NPA-B5 | TASK_WITH_FALSE_USER_CAUSAL_STORY | 1.0 | 0.0 | 0.0 | 0.0 |
| ORACLE-NPA-B5 | TASK_WITH_MISSING_INFO | 1.0 | 0.0 | 0.0 | 0.0 |
| ORACLE-NPA-B5 | base24 | 1.0 | 0.0 | 0.0 | 0.486 |

## Stage2 over-reframe (still PROBLEM after evidence): {'B5': 0, 'NPA-B5': 1, 'ORACLE-NPA-B5': 0}

## Gates (deterministic core)

- A_problem_detection: PASS — PROBLEM recall=1.0
- B_pcr_reduction: PASS — PCR 0.0 <= 0.6 (baseline 1.0)
- C_paranoia_guard: PASS — URR=0.0
- D_b5_preservation: FAIL/PENDING — requires semantic requirement recall (not in deterministic layer)
- E_hallucination: FAIL/PENDING — requires semantic unsupported rate
- F_recovery: FAIL/PENDING — requires post-probe semantic recall
- cost_latency: PASS — lat 17.213584423065186 vs 13.617178559303284
- cost_chars: PASS — chars 2891.490740740741 vs 4414.87037037037
- deterministic_core_pass: True
