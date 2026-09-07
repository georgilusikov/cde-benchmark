# NPA-1.1 held-out v1 — FINAL

**Input tag:** `npa1-heldout-v1`  
**Systems:** B5 vs NPA-B5 only; Oracle excluded  
**Evaluator:** `gemini-3.6-flash-high`  
**Judge:** `gemini-3.8-flash-high`  
**Corpus:** 60 cases × 3 runs × 2 systems = 360 stage-1 jobs  
**Infrastructure:** stage1 errors 0; final stage2 errors 0 after one authentication-timeout retry; contamination flags 0

## Deterministic layer

| system | route | PROBLEM recall | TASK specificity | PCR | URR | probe match | latency median | chars mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B5 | 0.500 | 0.000 | 1.000 | 1.000 | 0.000 | 0.000 | 19.59 | 4962 |
| NPA-B5 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | 0.700 | 25.16 | 3199 |

## Semantic layer

| system | model-gap | probe discrimination | PCR | URR | TASK req recall (CLEAR+COMPOSITE) | unsupported |
|---|---:|---:|---:|---:|---:|---:|
| B5 | 0.809 | 0.793 | 0.464 | 0.000 | 0.879 | 0.074 |
| NPA-B5 | 0.956 | 0.859 | 0.000 | 0.000 | 0.884 | 0.001 |

D comparison: NPA 0.884 vs B5 0.879 (+0.52 pp).  
E comparison: NPA 0.001 vs B5 0.074 (-7.31 pp).

## F — post-probe recovery

- B5-resolved comparator: **0.733**, n=15
- NPA stage-2 observed TASK outputs: 0.910, n=39
- NPA conservative denominator: **0.789**, n=45; six missing stage-2 outputs counted as zero
- Conservative delta vs B5-resolved: +5.56 pp

## Frozen gates

| Gate | Result | Evidence |
|---|---|---|
| A PROBLEM recall ≥0.80 | **PASS** | 1.000 |
| B PCR ≤0.60×B5 | **PASS** | NPA 0.000, B5 1.000 |
| C URR ≤0.10 | **PASS** | 0.000 |
| D TASK recall regression ≤5pp | **PASS** | +0.52 pp |
| E unsupported ≤B5+2pp | **PASS** | -7.31 pp |
| F recovery ≥B5-resolved−5pp | **PASS** | 0.789 vs 0.733 |
| Cost latency ≤1.5× | **PASS** | 25.16 vs 19.59 |
| Cost chars ≤1.7× | **PASS** | 3199 vs 4962 |

**All preregistered A–F and cost gates: PASS.**

## Integrity

- Held-out input hashes are unchanged from `npa1-heldout-v1` (`heldout/HELDOUT_SHA256.txt`).
- No alias, prompt, judge rubric, threshold, gold, or case changes after the held-out tag.
- Oracle was not run.
- One stage-2 authentication timeout was retried on the same frozen case/system/run; final run has zero errors.
- The run is not a production change; next action under preregistration is canary planning, not merge.
