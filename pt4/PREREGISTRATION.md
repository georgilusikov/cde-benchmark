# PT-4 — Placebo control for NEG

Frozen before any PT-4 evaluator call. In PT-1..PT-3 every added paragraph (PT, PTT, OUT, NEG, RD) lowered unsupported_confirmed_rate by about 0.015-0.020 against a B5 baseline of 0.025, and the B5 rows came from one run reused across experiments. NEG passed PT-2 only on that metric. Question: is NEG's drop specific to its content, or an effect of any extra paragraph / run timing?

- Systems in one fresh run (same seed shuffling, same evaluator): `B5`; `CTRL` = B5 + a neutral writing-style paragraph of NEG's length with no requirement content (`pt4/prompts/ctrl.md`); `NEG` = byte copy of `pt2/prompts/neg.md`.
- Data, models, judges, runs: as PT-1 (30 TASK cases, `gemini-4-hydrogen-high`, 3 runs, NPA-1 semantic judge and PT-1 test judge on `gemini-4-neon-medium`). Errored rows retried once; still-empty rows are dropped as missing, not scored 0.
- Decision (`pt4/score.py`): adopt NEG iff NEG vs CTRL unsupported Δ ≤ −0.01 with 95% CI upper bound < 0, and NEG passes every PT-1 HARM gate vs B5 from this run. Also reported: CTRL vs B5 (the size of the placebo effect).
