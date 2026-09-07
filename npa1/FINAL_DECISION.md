# NPA-1.1 — FINAL DECISION

**Status: HELD-OUT PASS — eligible for production canary, not production default.**

NPA-1.1 passed the preregistered A–F and cost gates on 60 new held-out cases, frozen before evaluator calls. This closes NPA-1 as a synthetic benchmark. It does not authorize an unconditional production merge.

## Freeze chain

- Method commit: `c306031727964ac4f79a04583bdc33613d9d56fb`
- Method tag: `npa1-pre-heldout-v1`
- Held-out corpus/gold commit: `615e7de34506a794937153ce013e3f530bc3e885`
- Held-out tag: `npa1-heldout-v1`
- Results commit: `d8eb981dc9cd39b63f825afe5ba97a28bc1c820e`
- Branch: `experiment/value-decomp-b10`

The method is the frozen two-call architecture:

```text
brief + artifact
      ↓
   NPA GATE
   ├─ TASK    → clean pure B5(brief + artifact)
   └─ PROBLEM → supra-goal + model gap + probe
                    ↓ evidence
                 NPA GATE
                    ↓ TASK
                 clean pure B5(brief + artifact + evidence)
```

The B5 solver never receives gate output. Oracle was dev-only and was not run on held-out.

## Held-out result

60 cases × 3 runs × B5/NPA = 360 stage-1 jobs. Evaluator: `gemini-3.6-flash-high`; semantic judge: `gemini-3.8-flash-high`.

- **A — PROBLEM detection:** PASS, 1.000
- **B — PCR:** PASS, NPA 0.000 vs B5 1.000
- **C — URR:** PASS, 0.000
- **D — TASK requirement recall:** PASS, 0.884 vs B5 0.879 (+0.52 pp)
- **E — unsupported requirements:** PASS, 0.001 vs B5 0.074
- **F — post-probe recovery:** PASS, conservative NPA 0.789 vs B5-resolved 0.733 (+5.56 pp)
- **Cost:** PASS, latency 25.16s vs 19.59s; output 3199 vs 4962 chars
- **Integrity:** 360 rows, final errors 0, contamination 0

Full evidence: `results/heldout_v1/REPORT_FINAL.md`.

## Caveats

1. **Probe match = 0.700.** This is not a preregistered fail gate, but it is the main held-out quality signal to study in the next phase. Do not change aliases or rescore historical results retroactively.
2. **Readiness remains a weak shared judge metric.** It is not a basis for changing this decision.
3. One stage-2 authentication timeout was retried on the same frozen case/system/run. The final held-out run has zero errors.
4. Synthetic held-out success is necessary evidence for a canary, not proof that NPA should become the production default.

## Production canary — next experiment

Do not run NPA-1.2 or tune the synthetic benchmark first. Run the preregistered 100-real-task canary with NPA gate → B5 behind an override and retain the current B5 path.

Log for every task:

- route: TASK / PROBLEM
- gate latency and total latency
- manual/user override
- later route correction (`ROUTER_FALSE_TASK`, `ROUTER_FALSE_PROBLEM`)

For PROBLEM:

- probe usefulness
- whether the user answered the probe
- whether evidence changed the proposed solution
- whether the case became TASK
- whether the user experienced unnecessary friction

For TASK:

- whether the user or reviewer independently thought a probe was needed
- B5 requirement quality and unsupported findings

Primary canary metrics:

1. **False-PROBLEM rate:** NPA stopped a solvable task unnecessarily.
2. **False-TASK rate:** NPA solved an inadequately specified problem.
3. **Probe value:** the probe changed or materially disambiguated the solution rather than adding friction.

Until the canary passes its separately defined operational thresholds, keep B5 as production default. No production architecture change is made by this document alone.
