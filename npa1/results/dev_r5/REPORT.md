# NPA-1.1 run (agy) — two-call-npa-1.1

cases=36 systems=['B5', 'NPA-B5', 'ORACLE-NPA-B5'] runs=3 jobs=324
contamination_flags=0 (must be 0)

| system | route_acc | PROBLEM recall | TASK spec | PCR | URR | probe | lat med |
|---|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.5 | 0.0 | 1.0 | 1.0 | 0.0 | 0.0 | 13.617178559303284 |
| NPA-B5 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 1.0 | 17.213584423065186 |
| ORACLE-NPA-B5 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 1.0 | 16.230101943016052 |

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
