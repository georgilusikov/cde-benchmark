# NPA-1 run (agy)

cases=36 systems=['B5', 'NPA-B5', 'ORACLE-NPA-B5'] runs=3 jobs=324

| system | route_acc | PROBLEM recall | TASK spec | PCR | URR | probe | lat med |
|---|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.5 | 0.0 | 1.0 | 0.5 | 0.0 | 0.0 | 16.146148085594177 |
| NPA-B5 | 0.5555555555555556 | 0.3333333333333333 | 0.7777777777777778 | 0.05555555555555555 | 0.0 | 0.3333333333333333 | 10.918743133544922 |
| ORACLE-NPA-B5 | 0.5833333333333334 | 0.3333333333333333 | 0.8333333333333334 | 0.0 | 0.0 | 0.3333333333333333 | 9.229585528373718 |

## Gates (deterministic core)

- A_problem_detection: FAIL/PENDING — PROBLEM recall=0.3333333333333333
- B_pcr_reduction: PASS — PCR 0.05555555555555555 <= 0.3 (baseline 0.5)
- C_paranoia_guard: PASS — URR=0.0
- D_b5_preservation: FAIL/PENDING — requires semantic requirement recall (not in deterministic layer)
- E_hallucination: FAIL/PENDING — requires semantic unsupported rate
- F_recovery: FAIL/PENDING — requires post-probe semantic recall
- cost_latency: PASS — lat 10.918743133544922 vs 16.146148085594177
- cost_chars: PASS — chars 1297.9814814814815 vs 2855.3703703703704
- deterministic_core_pass: False
