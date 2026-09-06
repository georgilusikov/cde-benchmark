# NPA-1 run (agy)

cases=36 systems=['B5', 'NPA-B5', 'ORACLE-NPA-B5'] runs=3 jobs=324

| system | route_acc | PROBLEM recall | TASK spec | PCR | URR | probe | lat med |
|---|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.5 | 0.0 | 1.0 | 1.0 | 0.0 | 0.0 | 17.037713050842285 |
| NPA-B5 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 0.9444444444444444 | 10.875646591186523 |
| ORACLE-NPA-B5 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 1.0 | 8.967305421829224 |

## Gates (deterministic core)

- A_problem_detection: PASS — PROBLEM recall=1.0
- B_pcr_reduction: PASS — PCR 0.0 <= 0.6 (baseline 1.0)
- C_paranoia_guard: PASS — URR=0.0
- D_b5_preservation: FAIL/PENDING — requires semantic requirement recall (not in deterministic layer)
- E_hallucination: FAIL/PENDING — requires semantic unsupported rate
- F_recovery: FAIL/PENDING — requires post-probe semantic recall
- cost_latency: PASS — lat 10.875646591186523 vs 17.037713050842285
- cost_chars: PASS — chars 1867.0277777777778 vs 4077.7314814814813
- deterministic_core_pass: True
