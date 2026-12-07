# PT-1..PT-5 summary (2026-12-06)

Ideas from DeadInternetStudios/100x-engineer-skill and two gaps found in the NPA-1 held-out B5 outputs, each tested as one paragraph added to frozen B5. Evaluator `gemini-4-hydrogen-high`, judges `gemini-4-neon-medium`, 30 held-out TASK cases × 3 runs, gates preregistered in each `ptN/PREREGISTRATION.md`.

| exp | candidate | result | note |
|---|---|---|---|
| PT-1 | PT: proof tests (planted fault + clean control) | FAIL | recall −0.03, gold-test recall −0.055, readiness 0.80 → 0.56; B5 on Hydrogen already writes falsifiable tests (0.97) with controls (0.92) |
| PT-1 | PTT: + term disambiguation | FAIL | recall −0.07, gold-test recall −0.13 |
| PT-2 | OUT: outcome vs output | FAIL | recall −0.015 |
| PT-2 | NEG: must-never requirements | PASS (benefit = unsupported −0.020) | every added paragraph cut unsupported by ~0.02 → placebo test PT-4 |
| PT-3 | RD: readiness defined | FAIL on a gate sized for the old 0.10 baseline | composite readiness 0.82 → 1.00 on Hydrogen, no harm |
| PT-3 | gold audit | 17/45 composite gold requirements not entailed by the brief | hand-checked; cleaned into `pt5/gold/heldout_task_v2.json` (106 → 96 scored) |
| PT-4 | NEG vs same-length neutral paragraph | solver done; judges/score were still running on the owner's Mac when the session hit its usage limit — results not committed | NEG not adopted until `pt4/score.py` says ADOPT_NEG |
| PT-5 | RD vs TF (two fields) on gold v2 | CHOICE = RD | action accuracy 1.00 both (B5 0.82); recall 0.989 / 0.980 (B5 0.983); one field is simpler |
| PT-6 | SO: TRIZ system operator (supersystem/subsystem/time) vs same-length placebo, on 14 new supersystem cases + gold v2 + 8 real past tasks | FAIL (not adopted) | B5N already catches all 10 supersystem defects (recall 1.00); no regression; real replay: no gain on supersystem issues vs B5N |
| PT-7 | QS: ask questions, answer by web search, then write; vs questions answered from the brief only (QB) | FAIL (not adopted) | real tasks +0.058 later issues vs B5N (all from search-findable issues: 0.70 vs 0.04), but unsupported claims 0.06→0.33 and no fix for clean-case over-caution |
| PT-8 | QSN: search only ≤3 decision-changing external facts, own section, no new requirements | FAIL (not adopted) | real +0.068 vs B5N with CI touching 0; unsupported 0.04→0.18; SEARCH-issue recall 0.33 (broad PT-7: 0.70); clean READY not improved |

Conclusions: B5 holds; adopt only the readiness definition (done in agent-system `skills/requirements/SKILL.md`). Use gold v2 for future work. On a stronger evaluator B5's recall on gold v2 is ~0.98, so this held-out set no longer discriminates; new hard cases are needed before any further prompt work. Any future "add a paragraph" experiment needs a same-length placebo arm.
