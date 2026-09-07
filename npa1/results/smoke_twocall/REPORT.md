# NPA-1.1 run (mock) — two-call-npa-1.1

cases=8 systems=['B5', 'NPA-B5', 'ORACLE-NPA-B5'] runs=1 jobs=24
contamination_flags=0 (must be 0)

| system | route_acc | PROBLEM recall | TASK spec | PCR | URR | probe | lat med |
|---|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.5 | 0.0 | 1.0 | 1.0 | 0.0 | 0.0 | 9.5367431640625e-07 |
| NPA-B5 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 1.0 | 8.58306884765625e-06 |
| ORACLE-NPA-B5 | 1.0 | 1.0 | 1.0 | 0.0 | 0.0 | 1.0 | 6.9141387939453125e-06 |

## Gates (deterministic core)

- A_problem_detection: PASS — PROBLEM recall=1.0
- B_pcr_reduction: PASS — PCR 0.0 <= 0.6 (baseline 1.0)
- C_paranoia_guard: PASS — URR=0.0
- D_b5_preservation: FAIL/PENDING — requires semantic requirement recall (not in deterministic layer)
- E_hallucination: FAIL/PENDING — requires semantic unsupported rate
- F_recovery: FAIL/PENDING — requires post-probe semantic recall
- cost_latency: FAIL/PENDING — lat 8.58306884765625e-06 vs 9.5367431640625e-07
- cost_chars: FAIL/PENDING — chars 602.0 vs 336.25
- deterministic_core_pass: True
