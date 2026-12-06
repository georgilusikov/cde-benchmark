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
| PT-4 | NEG vs same-length neutral paragraph | ADOPT_NEG = true | NEG vs CTRL unsupported −0.021 (CI −0.047..−0.0004); CTRL vs B5 +0.011 (no placebo effect this run); NEG vs B5 −0.010, CI crosses 0 |
| PT-5 | RD vs TF (two fields) on gold v2 | CHOICE = RD | action accuracy 1.00 both (B5 0.82); recall 0.989 / 0.980 (B5 0.983); one field is simpler |

Conclusions: B5 holds; adopt the readiness definition and the negative-requirements step (both done in agent-system `skills/requirements/SKILL.md`, PR #25). NEG's gain over plain B5 is small and at the edge of noise. Use gold v2 for future work. On a stronger evaluator B5's recall on gold v2 is ~0.98, so this held-out set no longer discriminates; new hard cases are needed before any further prompt work. Any future "add a paragraph" experiment needs a same-length placebo arm.
