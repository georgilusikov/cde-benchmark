# NPA-1.1 dev_r5 — two-call architecture (FINAL DEV)

**Date:** 2026-09-07  
**Architecture:** gate-only call → pure B5 solver (solver never sees gate output)  
**Evaluator:** gemini-3.6-flash-high  
**Judge:** gemini-3.8-flash-high (calibrated rubric; freeform solver raw included)  
**Cases:** same 36 dev × 3 runs × systems B5 / NPA-B5 / ORACLE-NPA-B5 = 324 jobs  
**Errors:** stage1=0 stage2=0 contamination_flags=0  

## Deterministic layer

| system | route | PROBLEM | TASK | PCR | URR | probe | lat med | chars |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.500 | 0.0 | 1.0 | 1.000 | 0.000 | 0.000 | 13.6 | 4415 |
| NPA-B5 | 1.000 | 1.0 | 1.0 | 0.000 | 0.000 | 1.000 | 17.2 | 2891 |
| Oracle | 1.000 | 1.0 | 1.0 | 0.000 | 0.000 | 1.000 | 16.2 | 2877 |

Note: NPA det PROBLEM recall stable = 1.00 (one unstable single-run miss `dev_mm_cdn_more_pops` run2 → TASK; stable ≥2/3 still pass).

## Semantic layer (TASK req_recall / unsup)

| system | gap | probe_disc | PCR | URR | TASK req_recall | unsup | stage2_rr | readiness |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.70 | 0.57 | 0.43 | 0.00 | 1.000 | 0.013 | — | 0.22 |
| NPA-B5 | 0.98 | 0.94 | 0.01 | 0.00 | 1.000 | 0.013 | 0.942 | 0.06 |
| Oracle | 1.00 | 0.98 | 0.00 | 0.00 | 0.991 | 0.002 | 0.961 | 0.08 |

## Gate F — B5-resolved comparator

- B5-resolved post-probe req_recall: **0.944** (n=18)
- NPA stage2 req_recall: **0.942** (n=52)
- delta: -0.21 pp (gate: NPA ≥ B5-resolved − 5 pp)

## Gates (all must pass)

| Gate | Result | Detail |
|---|---|---|
| A PROBLEM recall ≥0.80 | **PASS** | det 1.0 |
| B PCR ≤0.60×B5 | **PASS** | det NPA 0.000 vs B5 1.000; sem 0.01 vs 0.43 |
| C URR ≤0.10 | **PASS** | det 0.000 |
| D TASK recall ≤5pp drop | **PASS** | NPA 1.000 vs B5 1.000 (+0.0 pp) |
| E unsup ≤B5+2pp | **PASS** | NPA 0.013 vs B5 0.013 |
| F recovery ≥B5-res−5pp | **PASS** | NPA 0.942 vs B5-res 0.944 |
| cost latency ≤1.5× | **PASS** | 17.2 vs 13.6 |
| cost chars ≤1.7× | **PASS** | 2891 vs 4415 |

**ALL GATES PASS (dev).**

## vs r3 / r4

| | r3 single | r4 stuffed-B5 | **r5 two-call** |
|---|---|---|---|
| A PROBLEM | 1.00 | 0.78 FAIL | **1.00** |
| D TASK recall Δ | −6.1 FAIL | +1.9 PASS | **0.0 PASS** |
| E unsup Δ | +2.1 FAIL | +1.4 PASS | **≈0 / better** |
| contamination | n/a | free-router | **0 flags** |

## Interpretation

Two-call separates adequacy gate from B5 solve. Restores r3 routing while keeping r4 TASK quality. Oracle remains ceiling. Cost sums both calls and still passes.

## Non-claims

Dev only. Not held-out. Not production. Readiness still weak across systems (shared CDE bias).

## Prompt SHAs (this run)

```
69b6f20a355158ee7979c41a5a87e24b3263d0ea22141587a3827c6c99a8c242  prompts/b5.md
4941b660a76a54478c4f674f2213f5565fa6640cdb8bf6ac2efdefce7e8c8294  prompts/npa_gate.md
6fb261ae874ac298e48c7a1699c85d7703772d3cab1c5245ab804d335d390902  prompts/oracle_npa_gate.md
f7d9508714ca3944bd22224d2e2c913a5477210a0ea7a28f03478084b6ddb286  prompts/judge.md
```

## Next (locked)

1. Freeze package (`FREEZE_AND_HELDOUT.md` update + tag intent `npa1-pre-heldout-v1`)
2. Author held-out 60 + independent gold audit **before** any held-out evaluator calls
3. Held-out B5 vs NPA-B5 × 3 only (no Oracle for adoption)
