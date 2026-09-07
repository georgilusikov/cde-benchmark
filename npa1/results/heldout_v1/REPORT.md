# NPA-1.1 run (agy) — two-call-npa-1.1

cases=60 systems=['B5', 'NPA-B5'] runs=3 jobs=360
contamination_flags=0 (must be 0)

| system | route_acc | PROBLEM recall | TASK spec | PCR | URR | probe | lat med |
|---|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.5 | 0.0 | 1.0 | 1.0 | 0.0 | 0.0 | 19.5899555683136 |
| NPA-B5 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.7 | 25.157960295677185 |

## Gates (deterministic core)

- A_problem_detection: PASS — PROBLEM recall=1.0
- B_pcr_reduction: PASS — PCR 0.0 <= 0.6 (baseline 1.0)
- C_paranoia_guard: PASS — URR=0.0
- D_b5_preservation: FAIL/PENDING — requires semantic requirement recall (not in deterministic layer)
- E_hallucination: FAIL/PENDING — requires semantic unsupported rate
- F_recovery: FAIL/PENDING — requires post-probe semantic recall
- cost_latency: PASS — lat 25.157960295677185 vs 19.5899555683136
- cost_chars: PASS — chars 3199.1444444444446 vs 4961.594444444445
- deterministic_core_pass: True
