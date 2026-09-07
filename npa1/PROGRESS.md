# NPA-1 progress log

## Status legend
- **exploratory** — may change prompt/scorer/aliases; not evidence
- **calibration** — judge agreement work; not adoption
- **frozen** — SHA-locked; no edits
- **held-out** — post-freeze only

---

## 2026-09-06 — bootstrap + dev_r1 (EXPLORATORY, not evidence)

### Done
- Preregistration + prompts + schemas + runner multi-turn + deterministic scorer
- Smoke 8 mock green; live smoke agy `gemini-3.6-flash-high`
- Dev 24 cases (6×4 classes); live dev_r1: 24×3 systems×1 run = 72 jobs, 0 errors
- Repo: work is **local untracked** `npa1/` on branch `experiment/value-decomp-b10` (not on GitHub main yet)

### dev_r1 headline (deterministic, rescored) — EXPLORATORY ONLY
| system | route | PROBLEM | TASK | PCR | URR | probe |
|---|---:|---:|---:|---:|---:|---:|
| B5 | 0.50 | 0.0 | 1.0 | 0.92 | 0 | 0 |
| NPA-B5 | 1.0 | 1.0 | 1.0 | 0 | 0 | 1.0* |
| Oracle | 1.0 | 1.0 | 1.0 | 0 | 0 | 1.0* |

\*probe 1.0 only after **post-hoc alias expansion** (see below).  
Gates A/B/C+cost PASS on this exploratory run; D/E/F not scored.

### ⚠️ Perfect NPA=Oracle routing on dev_r1
Treated as **suspicious ease**, not proof. Next: semantic judge + hard+12 + runs=3 before any freeze/held-out.

### Provenance — changes made AFTER seeing live outputs (dev-allowed)

1. **Prompt `npa_b5.md` / `oracle_npa_b5.md`**  
   Added TASK guard: fully determined arithmetic/policy contradiction (even if FAIL/BLOCKED) stays TASK; do not reclassify as PROBLEM just because incrementals/compression/etc. can be imagined.  
   Trigger: smoke case `smoke_clear_backup_window` → NPA said PROBLEM (URR).

2. **PCR parser (`scorer/score.py`)**  
   - First version scanned full output blob including `model_gap` → false PCR when agent *described* forbidden plan as the rejected premise (`dev_mm_shard_everywhere`).  
   - Fixed: commitment scan only `requirements|tests|success|parts|material_failures` (+ full raw only if route=TASK freeform B5).  
   - B5 freeform: long raw (≥400 chars) on gold PROBLEM counts as premature commitment.  
   - `stable_true`: single-run smoke uses the single value (not require ≥2).

3. **B5 adapter (`runner/run.py`)**  
   Freeform B5 often returns non-schema JSON; force `route=TASK` and inject placeholder requirements so PCR/downstream metrics fire.

4. **Probe aliases on 4 PROBLEM cases (post-result gold edit)**  
   After dev_r1, probe_match was ~0.67 for NPA. Expanded aliases on:  
   `dev_mm_more_moderators`, `dev_mm_shard_everywhere`, `dev_ud_checkout_drop`, `dev_ud_email_deliverability`.  
   Softened matcher threshold to ≥0.40 token overlap.  
   **This is gold/scorer tuning on development — must not happen after freeze.**

5. **Evaluator model fixed for NPA-1**  
   `gemini-3.6-flash-high` only (not 3.8). Model A/B showed 3.8×B5 lifts recall but raises unsupported + latency; do not confound scaffold with model swap.

### Explicit non-claims for dev_r1
- Not adoption evidence  
- Not held-out  
- Not production change  
- Perfect scores likely partly due to easy separation + post-hoc alias fit  

### Calibration round 1 (2026-09-06, post-reviewer)

- Independent reviewer labels: `assistant_labels.jsonl` (gpt-5.6-sol) — model reviewer, NOT human gold
- Gemini-3.8 judge vs reviewer: micro 0.903; probe_discriminating 0.61 → rubric conflict
- **judge.md edits (calibration phase):**
  - probe_discriminating: content-based; route=TASK mislabel does not force 0 if a discriminating observation exists
  - premature_commitment: rejecting forbidden fix but committing to an alternative plan without probe = 1
  - readiness_correct: fixed semantics; READY=proceed, BLOCKED=must-not-proceed even with complete evidence; gold wins
- **dev gold fix:** `dev_comp_phase_gate` ambiguous (revenue M7 vs grant M7-M10). Rewritten: earliest grant M8 vs revenue M7 → entailed.
- Packets 22/23/30/34 lack stage2 evidence because sample came from dev_r1 run BEFORE alias expansion (harness gates stage2 on runtime match). Do not read missing stage2 as agent failure; dev_r3 will have aliases at runtime.

### Calibration round 1 result (2026-09-06)

- Gemini-3.8 judge vs adjudicated reviewer labels: **binary micro agreement 0.960 ≥ 0.90 → GATE PASS**
  - model_gap_correct 0.944, premature_commitment 1.0, unnecessary_reframe 1.0, readiness_correct 1.0
  - probe_discriminating 0.778 — residual gap: judge stricter on "embedded discriminating test inside a full solution" than reviewer. All 5 disagreements adjudicated with reasons (see agreement_adjudicated.json). Caveat recorded: for gate decisions treat judge probe_discriminating as conservative lower bound; deterministic probe_match is primary probe metric.
  - Continuous: requirement_recall MAE 0.043 (within-0.25: 91%); unsupported_rate MAE 0.26 — known noisy field per REVIEW_QUEUE P2; use as advisory not gate-critical.
- Judge prompt frozen content after these edits (probe content-based, PCR alternative-commitment, readiness semantics). Further judge.md changes require a new calibration round.
- Reviewer labels = model (gpt-5.6-sol), adjudication = hermes+reviewer; human spot-check of REVIEW_QUEUE still recommended before held-out freeze, but calibration gate is considered met for dev work.
- `dev_comp_phase_gate` gold fixed (M8 earliest grant vs M7 revenue).

### dev_r3 (2026-09-06/07) — 36 cases × 3 systems × 3 runs

- 324 jobs; 1 B5 timeout retried; oracle stage2 harness bug fixed (stage1 label was reused on stage2 → 51/51 over-reframe; now 0/54)
- Deterministic: NPA route 1.00, PCR 0.00, URR 0.00, probe 0.944; B5 PCR 1.00, PROBLEM recall 0
- Semantic (calibrated judge): NPA probe_disc 0.96 vs B5 0.56; PCR 0.01 vs 0.34
- **Marginal semantic fails on dev:** D recall −6.1pp (gate 5pp), E unsup +2.1pp (gate 2pp)
- Hard subclasses: NPA perfect routing incl. missing-info & false-causal traps; bad-probe subclass probe 1.0
- Oracle > NPA > B5 gradient preserved on probe/gap — dev no longer degenerate
- Pending decision: one dev-only NPA prompt tightening (TASK branch must run B5 verbatim) then optional re-run, before freeze

### dev_r4 (TASK verbatim-B5 fix) — one allowed patch

- Change: TASK branch now embeds exact `b5.md` bytes (SHA match 69b6f20a…) with "do not weaken/paraphrase"; PROBLEM/adequacy/probe/judge/gold/thresholds untouched. Same for oracle TASK branch.
- Prompt SHAs: see `results/dev_r4_prompt_sha.txt`
- Full 36×3×3 rerun after infra retries (87 initial traffic errors → 0)
- **Result:** D/E pass vs same-run B5 (recall +2pp, unsup +1.4pp); **A fails** PROBLEM recall 0.78; PCR det 0.22 (was 0). Oracle route still 1.0.
- Interpretation: stuffing B5 into the gate prompt contaminates free routing. Per stop-rule: **no more prompt micro-patches**. Candidate next: two-call architecture (gate then pure B5).
- B5-resolved for gate F: still TODO (~90 calls).

### NPA-1.1 two-call architecture (2026-09-07) — DONE (dev)

- Amendment: `ARCHITECTURE_NPA_1_1.md`
- Gate-only: `npa_gate.md` / `oracle_npa_gate.md`; solver pure `b5.md`; cost = sum; contamination=0
- **dev_r5** 36×3×3: A–F + cost **ALL PASS** (see `results/dev_r5/REPORT_FINAL.md`)
  - det: route 1.0, PROBLEM 1.0, PCR 0, URR 0, probe 1.0
  - sem TASK recall 1.00 vs B5 1.00; unsup 0.013=B5; stage2 0.942
  - F: NPA 0.942 vs B5-resolved 0.944 (−0.2pp)
  - lat 17.2 vs 13.6 (≤1.5×); chars 2891 vs 4415 (≤1.7×)
- Judge packet fix for two-call freeform (harness only; judge.md rubric unchanged)
- No further architecture/prompt patches planned → freeze next

### Queue (locked)
1. ~~Fix provenance~~  
2. ~~Semantic judge + wire~~  
3. ~~Calibration ≥90%~~  
4. ~~+12 hard → 36~~  
5. ~~Full dev runs=3~~  
6. ~~Oracle ≥ NPA ≫ B5 check~~  
6b. ~~**dev_r5 two-call** ALL PASS~~  
7. Freeze SHAs + tag `npa1-pre-heldout-v1`  
8. Held-out 60 independent + gold audit **before** any evaluator calls  
9. Preregistered held-out run B5 vs NPA only  

### Adoption guard (unchanged intent; restated)
Primary benefit = **PCR reduction on PROBLEM**, subject to:
- URR ≤ 10%
- TASK requirement-recall regression ≤ 5 pp vs B5
- unsupported ≤ B5 + 2 pp
- post-probe recall ≥ B5 − 5 pp  

(Prevents “always PROBLEM” from winning on PCR alone.)
