# Requirements B5: counterexamples on export and calendar seams

Frozen synthetic follow-up (2026-12-10). This is an experiment artifact, not a change to the Requirements skill or to the original CDE verdict. The four briefs adapt two scenarios already examined during an earlier pilot, so these results are diagnostic, not independent product validation.

## Method

One model (Gemini 4 Neon Low via Antigravity), four briefs, three arms, three repeats: 36 live generations. Each generation proposed two executable checks through a common structured-output adapter. B uses ordinary B5 reasoning, N adds a neutral instruction, and X adds the Socratic counterexample instruction. Both additions are 417 characters. The model saw the contract but not the reference programs, mutants or witnesses. No model judge was used: both proposed checks must pass the reference, and at least one must fail a mutant. For this pilot, stable means at least two of three repeats.

- **Export:** verify SKU-to-count mappings, not merely the set of exported SKUs. The two mutants break mapping independently on sort and hide.
- **Calendar:** verify participant-visible state after a delayed confirmation finishes following cancellation. One mutant preserves correct internal state but shows the event as active to the participant; the other resurrects both states.
- **Controls:** correctly functioning export and a simple calendar path with cancellation explicitly out of scope.

## Observed results

| Arm | Export: mapping after sort | Calendar: stale participant view | Export: mapping after hide | Calendar: both states resurrected | Clean suites passed |
| --- | ---: | ---: | ---: | ---: | ---: |
| B | 2/3 | 3/3 | 3/3 | 3/3 | 6/6 |
| N | 3/3 | 3/3 | 3/3 | 3/3 | 6/6 |
| X | 0/3 | 3/3 | 3/3 | 3/3 | 6/6 |

X selected the hide toggle in all three export repeats, held sort at input order, and missed the sort-specific mutant. The same test did catch the hide-specific mutant. The cases support retaining the fixture and not requiring the counterexample prompt by default. Mutants within one family are correlated; three repeats are not three independent products. The adapter exposes the input/output contract; this does not establish native skill behavior, production failures, or wider effectiveness.

## Replay the frozen run

No credentials, network, or original skill file required.

```sh
cd experiments/socratic-seams-2026-12-10
python3 oracle.py
python3 run.py score
git diff --exit-code -- results.json
```

The public experiment publishes the synthetic briefs, normalized responses, exact scorer/oracle and outcome. Raw CLI output, prompt dumps, and the private-repository B5 source are not included. The original source SHA-256 remains in `frozen.sha` as a provenance pin. To generate again, use an isolated copy with an authorized private B5 snapshot named `b5.md` matching that hash, authenticated Antigravity with `gemini-4-neon-low`, and an empty `out/` directory, then run `python3 run.py run`. Keep actual prompt and transport outputs local. A new generation is not the frozen recorded experiment.
