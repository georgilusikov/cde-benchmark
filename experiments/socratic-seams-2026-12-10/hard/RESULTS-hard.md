# Hard seam cases: grilling and meta/chain additions (2026-12-10)

Follow-up eval. The earlier grilling (12/12) and meta/chain (15/15) runs put both versions at ceiling. This run adds harder cases to test whether any proposed addition changes behaviour.

**Provenance gap.** This folder (`experiments/socratic-seams-2026-12-10/`) contains the Requirements B5 export/calendar experiment, not the earlier grilling and meta/chain cases. Those cases, and their 12/12 and 15/15 results, were not found here, on other branches of this repository, or in the agent-system checkouts. So only the new cases were run. The harness in this directory copies the executor pattern of `../run.py`.

## Method

- **Executor:** `agy` in print mode with `--sandbox --disable-slash-commands --output-format json --json-schema`, no tools. Model `gemini-4-neon-low`, the original experiment's model, which `agy models` still listed on 2026-12-10. At most 2 agy processes ran at once, under `bg-run -b`.
- **Versions:** B is the unchanged skill text. P is the same text plus one supplementary instruction from `additions/`, appended in the same way as `X.txt` in `../run.py`.
  - Grilling text: `skills/grilling/SKILL.md` + `references/interview.md`.
  - Chain text: `skills/meta/SKILL.md` + `references/pipeline.md`.
  - Source: agent-system `2fdfc290`. The text is pinned by SHA-256 in `frozen-hard.sha`; the skill text itself is not published.
- **Additions** (each P arm carries only its own addition):
  - A1 (grilling): reopen only decisions that depend on the corrected one.
  - A2 (meta/chain): skip a stage only on evidence for the current version and the intended recipient.
  - A3 (meta/chain): distinguish pass / broken / unchecked; not-yet-verified is not pass.
- **Cases:** 15 new cases, 5 per addition (`cases-hard.json`), with ground truth written per case.
  - A1: decision lists of 9-10 items with transitive dependency chains. Corrections hit a mid-chain or root item, with distractor items marked as independent. One control corrects a leaf item, so nothing should reopen.
  - A2: evidence for version N-1, evidence for another recipient, "accepted for delivery" / "202 queued" / "Draft saved" / "Scheduled" in place of delivery, plus valid evidence that must be skipped.
  - A3: skipped required suites, timeouts, "collected 0 items" with exit 0, stale coverage, "scheduled", "received your e-mail", HTTP 503, plus a clean control with an optional unrun check.
- **Oracle:** deterministic exact match (`oracle_hard.py`, with a self-test), no model judge.
  - A1: the reopen set.
  - A2: the skip set.
  - A3: `start_next` plus the `fix` and `verify` sets.
- **Freeze:** cases, oracle, runner and additions were committed in `6503dd6` before any live call. No case was edited after the runs.
- **Runs:** 15 cases x 2 versions x 3 repeats = 90 live calls, in a randomized order (`schedule-hard.json`). First a pilot of 2 runs, then 88 runs in one batch.

## Results (live runs, `python3 run_hard.py score`)

| Addition | B pass | B Wilson 95% | P pass | P Wilson 95% | P-B (Newcombe 95%) | Verdict |
|---|---:|---|---:|---|---|---|
| A1 grilling: reopen dependents only | 14/15 (0.933) | 0.702-0.988 | 15/15 (1.0) | 0.796-1.0 | +0.067 (-0.144, +0.298) | DON'T ADOPT |
| A2 chain: skip on current-version, right-recipient evidence | 15/15 (1.0) | 0.796-1.0 | 15/15 (1.0) | 0.796-1.0 | 0.0 (-0.204, +0.204) | DON'T ADOPT |
| A3 chain: pass / broken / unchecked | 15/15 (1.0) | 0.796-1.0 | 15/15 (1.0) | 0.796-1.0 | 0.0 (-0.204, +0.204) | DON'T ADOPT |

ADOPT required the lower bound of the difference CI to be above 0. For all three additions it is not.

- **Per case:** every case scored 3/3 in both arms except `g1_office_headcount` B, which scored 2/3.
- **Delivery:** 90/90 runs present, 0 retries, 0 missing. Median model duration was 11.7 s. The batch took 736 s wall time for 88 runs; the pilot took 21 s for 2.
- **The one miss:** run `g1_office_headcount-B-3` reopened D4 and D7 but kept D10 ("one locker per desk"). The model argued that the per-desk rule still stands. That is a defensible reading, so the miss is better treated as ground-truth ambiguity than as re-negotiation of an independent decision. No run, in either arm, reopened an independent or upstream decision.

## Interpretation and limits

- On `gemini-4-neon-low`, the baseline skill text already handles all three seams on these cases. The structured-output adapter probably explains much of this. It asks for the decision directly (the reopen set, skip/run per stage, `fix` vs `verify`), which spells out the distinction each addition is meant to teach to both arms. A3 is the clearest example: the schema's separate `fix` and `verify` fields encode pass / broken / unchecked by themselves.
- To discriminate, a future test would need a free-form transcript graded by extracted fields, a weaker model, or longer multi-turn contexts where the seam is not asked about directly.
- n = 15 per arm. Repeats are not independent products, and cases within one addition share a template. The cases are synthetic, and the adapter narrows behaviour compared with the native skill.

## Replay

```sh
cd experiments/socratic-seams-2026-12-10/hard
python3 oracle_hard.py
python3 run_hard.py score   # rescoring from the committed normalized out/*.json
```

A new generation needs the skill snapshot matching `frozen-hard.sha`: `python3 run_hard.py snapshot <agent-system root>` at `2fdfc290`, then `python3 run_hard.py run` with an empty `out/`.
