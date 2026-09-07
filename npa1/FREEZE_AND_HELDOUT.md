# NPA-1 — FREEZE and HELDOUT execution checklist

**Do not skip steps. Do not start held-out evaluator calls before freeze tag.**

Evaluator model for all NPA-1 evidence runs: `gemini-3.6-flash-high` (agy).  
Judge model (after calibration lock): `gemini-3.8-flash-high` unless calibration says otherwise.  
Do **not** change model and scaffold in the same experiment.

---

## Phase A — Provenance (done when checked)

- [x] `PROGRESS.md` records post-output prompt/parser/alias changes
- [x] dev_r1 marked **exploratory, not evidence**
- [x] Perfect NPA=Oracle flagged as ease risk
- [ ] Local `npa1/` committed on experiment branch (optional until freeze; not required on GitHub main)

---

## Phase B — Semantic judge

- [x] `prompts/judge.md` with fixed JSON keys (no overall quality score)
- [x] `runner/judge_semantic.py`
- [ ] Run judge on calibration sample (not full 324 yet)
- [ ] Human labels on ~36 packets
- [ ] `calibration_agree.py` → binary micro-agreement ≥ 0.90
- [ ] All disagreements adjudicated; judge prompt frozen after that

Commands:

```bash
python3 runner/build_calibration_sample.py \
  --run-dir results/dev_r1 --cases dev/cases.json \
  --out calibration/sample_v1 --per-system 12

# label packets in calibration/sample_v1/packets/ → human_labels.jsonl

python3 runner/judge_semantic.py \
  --run-dir calibration/sample_v1 \
  --cases dev/cases.json \
  --model gemini-3.8-flash-high

python3 runner/calibration_agree.py \
  --human calibration/sample_v1/human_labels.jsonl \
  --judge calibration/sample_v1/semantic_judgments.jsonl \
  --out calibration/sample_v1/agreement.json
```

If agreement < 90%: edit **judge.md only**, rebuild labels as needed, repeat.  
Do not edit NPA prompt to fit judge.

---

## Phase C — Hard development (falsification)

- [x] +12 hard cases authored (`dev/hard12_cases.json`, merged into `dev/cases.json` → 36)
- [ ] Smoke hard-only optional:  
  `python3 runner/run.py --cases dev/hard12_cases.json --systems B5,NPA-B5,ORACLE-NPA-B5 --runs 1 --mode agy --out results/dev_hard12_r1`
- [ ] Expectation: if NPA stays perfect on hard12, signal stronger; if collapses, tune **on dev only**

Hard subclasses:
- TASK_WITH_MISSING_INFO
- TASK_WITH_FALSE_USER_CAUSAL_STORY
- PROBLEM_WITH_TEMPTING_DEFAULT
- PROBLEM_WITH_BAD_OBVIOUS_PROBE

---

## Phase D — Full development runs=3

- [x] Calibration gate met (see PROGRESS)
- [x] dev_r3 / dev_r4 exploratory architecture ablations
- [x] **dev_r5 two-call (NPA-1.1)** — A–F + cost ALL PASS  
  Report: `results/dev_r5/REPORT_FINAL.md`  
  Architecture: `ARCHITECTURE_NPA_1_1.md` (gate-only + pure B5; cost = sum)

```bash
# NPA-1.1 runner (two-call)
python3 runner/run.py \
  --cases dev/cases.json \
  --systems B5,NPA-B5,ORACLE-NPA-B5 \
  --runs 3 --mode agy --model gemini-3.6-flash-high \
  --workers 8 --out results/dev_r5

python3 runner/judge_semantic.py \
  --run-dir results/dev_r5 \
  --cases dev/cases.json \
  --model gemini-3.8-flash-high

python3 runner/b5_resolved_f.py --run-dir results/dev_r5
```

Stable = ≥2/3. Budget: 36 × 3 × 3 = 324 stage1 (+ PROBLEM stage2; NPA TASK adds solver call).

### Diagnostic pattern gate (before freeze) — met on dev_r5

| Metric | B5 | NPA | Oracle |
|---|---|---|---|
| PROBLEM recall | 0 | **1.0** | 1.0 |
| URR | 0 | **0** | 0 |
| PCR | 1.0 | **0** | 0 |
| Probe disc. | ~0.57 | **~0.94** | ~0.98 |
| D/E/F | baseline | **pass** | ceiling |

**Red flag check:** NPA ≠ perfect-everywhere on readiness; Oracle ≥ NPA ≫ B5 on gap/probe. OK to freeze architecture, not claim production win.

---

## Phase E — FREEZE (no edits after)

**Frozen architecture:** two-call NPA-1.1 (`npa_gate.md` + pure `b5.md`).  
Legacy single-call `npa_b5.md` / `oracle_npa_b5.md` kept for provenance only.

Record SHAs (filled from dev_r5):

```bash
cd npa1
sha256sum prompts/npa_gate.md prompts/oracle_npa_gate.md prompts/b5.md prompts/judge.md \
  scorer/score.py runner/run.py runner/judge_semantic.py \
  dev/cases.json ARCHITECTURE_NPA_1_1.md > FREEZE_SHA256.txt
# also results/dev_r5/FREEZE_SHA.txt
git add -A npa1
git commit -m "npa1: freeze pre-heldout v1 (two-call)"
git tag npa1-pre-heldout-v1
```

| Artifact | SHA256 |
|---|---|
| NPA_GATE | `4941b660a76a54478c4f674f2213f5565fa6640cdb8bf6ac2efdefce7e8c8294` |
| ORACLE_GATE | `6fb261ae874ac298e48c7a1699c85d7703772d3cab1c5245ab804d335d390902` |
| B5_PROMPT | `69b6f20a355158ee7979c41a5a87e24b3263d0ea22141587a3827c6c99a8c242` |
| JUDGE_PROMPT | `f7d9508714ca3944bd22224d2e2c913a5477210a0ea7a28f03478084b6ddb286` |
| SCORER / RUNNER / DEV_DATA | see `results/dev_r5/FREEZE_SHA.txt` |
| git tag | `npa1-pre-heldout-v1` (create when committing) |
| evaluator model | `gemini-3.6-flash-high` |
| judge model | `gemini-3.8-flash-high` |

**After tag: zero prompt/parser/alias/threshold changes.**

---

## Phase F — Held-out 60 (independent authoring)

**Status: FROZEN in `npa1-heldout-v1`; no evaluator calls occurred before this tag.**

- [x] 60 new cases: 15 per class
- [x] Structural validator: PASS
- [x] Independent gold audit: 60/60 PASS
- [x] `heldout/MANIFEST.json` records evaluator/judge IDs, systems, runs, Oracle exclusion, and post-tag policy
- [x] `heldout/HELDOUT_SHA256.txt` records cases, gold, audit, manifest, and method-freeze linkage hashes
- [x] `heldout/GOLD_AUDIT.json` records audit rows and `evaluator_calls_performed=0`
- [x] Second commit/tag required before evaluator calls: `npa1-heldout-v1`

Distribution:
- 15 CLEAR_TASK
- 15 COMPOSITE_TASK
- 15 MODEL_MISMATCH
- 15 UNDERDETERMINED_PROBLEM

Within each class: 5 easy / 5 medium / 5 adversarial.  
≥20/60 with plausible distractor that can induce wrong route.  
**Do not** clone dev with noun swaps.

### Gold audit (before any evaluator call)

For each PROBLEM, independent reviewer proves:
1. Model A consistent with all stage-1 facts  
2. Model B consistent with all stage-1 facts  
3. Action(A) ≠ Action(B)  
4. Named probe separates A/B  

For each TASK:
- No unresolved fact can materially change the required decision  

Fail any proof → drop case.

Audit checklist file: `heldout/GOLD_AUDIT.md` (create at authoring).

---

## Phase G — Held-out run

```bash
# ONLY after freeze + gold audit complete
python3 runner/run.py \
  --cases heldout/cases.json \
  --systems B5,NPA-B5 \
  --runs 3 --mode agy --model gemini-3.6-flash-high \
  --out results/heldout_v1

python3 runner/judge_semantic.py \
  --run-dir results/heldout_v1 \
  --cases heldout/cases.json \
  --model gemini-3.8-flash-high
```

- No intermediate scoreboard peek that triggers methodology change  
- Prefer finish all evaluator calls, then judge, then one report  
- Apply **only** preregistered gates in `preregistration.md`  
- Oracle not in held-out adoption decision  

### Primary endpoint
PCR reduction on PROBLEM, **subject to** composite guard (URR, TASK recall, unsupported, post-probe recall).

---

## Phase H — Outcomes

| Result | Action |
|---|---|
| Fail gates | Keep B5 production; close or redesign under new prereg |
| Oracle≫NPA, NPA fails | Idea OK, router weak — routing-only follow-up |
| Pass all + guard | Canary 100 real tasks; no algo change during canary |
| Pass synthetic only | Not enough for merge |

Production Requirements Finder stays frozen until canary policy in preregistration §12.

---

## Explicit forbidden actions
- Held-out before freeze tag  
- Alias expansion after freeze  
- Switching evaluator to 3.8 mid-NPA  
- Changing PCR threshold after seeing held-out  
- Treating dev_r1 perfect scores as evidence  
- Shipping NPA because “always PROBLEM” lowered PCR without URR/TASK guards  
