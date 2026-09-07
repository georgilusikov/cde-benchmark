# NPA-1.1 — Architecture amendment (two-call)

**Status:** execution-architecture change only (dev cycle)  
**Date:** 2026-09-07  
**Does not change:** hypothesis, gold, judge rubric, cases, gate thresholds  
**Changes:** single-call composition → gate call + pure B5 solver call

## Motivation (from dev_r3 / dev_r4)

- r3 (paraphrased TASK branch): A/B/C strong; D/E marginal fail vs B5.
- r4 (verbatim B5 stuffed into same prompt): D/E recovered; **A regressed** PROBLEM recall 1.00 → 0.78. Oracle forced-route stayed 1.00.
- Causal read: NPA idea intact; conflict is two jobs in one context (“solve B5” vs “decide whether solvable”).

## Architecture

### Systems

| Arm | Execution |
|---|---|
| **B5** | Single call: pure `prompts/b5.md` (unchanged) |
| **NPA-B5** | Call 1 gate-only `prompts/npa_gate.md` → if TASK, Call 2 pure `b5.md` on brief+artifact only |
| **ORACLE-NPA-B5** | Same two-call; Call 1 uses `oracle_npa_gate.md` with gold route injected |

### Contamination rule (hard)

Solver call **must not** see gate output (no gate JSON, no gate rationale).  
Only brief + artifact (+ probe evidence on stage-2). Otherwise contamination returns via message instead of prompt.

### Cost accounting

- Latency and char cost for NPA/Oracle = **sum of gate + solver** calls (solver omitted on PROBLEM stop).
- Thresholds unchanged (lat ≤ 1.5× B5; chars ≤ 1.7× B5).

### Stage-2 (PROBLEM → evidence)

1. Gate again on brief + artifact + evidence (no prior agent output).
2. If TASK → pure B5 on brief + artifact + evidence.
3. If still PROBLEM → stop/probe fields only.

## Frozen single-call artifacts (r4)

Left on disk for provenance; **not used** by two-call runner:

- `prompts/npa_b5.md` (SHA r4)
- `prompts/oracle_npa_b5.md` (SHA r4)

Active two-call prompts:

- `prompts/npa_gate.md`
- `prompts/oracle_npa_gate.md`
- `prompts/b5.md` (byte-identical solver)

## Dev experiment (dev_r5)

- Same 36 cases × 3 runs × systems B5, NPA-B5, ORACLE-NPA-B5
- Evaluator: `gemini-3.6-flash-high` (unchanged)
- Judge: same calibrated `judge.md`
- Expected falsifiable picture: A ~r3 (≥0.80, prefer ~0.95+); B/C hold; D/E ~r4; Oracle ceiling; cost pass
- If A–E pass → B5-resolved F → freeze → held-out 60
- If trade-off again → close NPA-1 (stop further architecture fit to dev)

## Non-claims until held-out

Dev two-call result is architecture-ablation evidence only, not production adoption.
