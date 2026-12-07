# PT-7 — Ask, search, then write: does a question-and-search step help /requirements?

Frozen before the full PT-7 run (one 8-row smoke on one real task was run only to check the harness: tool permissions and output; it is discarded). Owner, 2026-12-07: "maybe /requirements should find additional facts: it asks questions, searches for them itself, and only then writes the requirements." Coordinator: test on the 8 real tasks from PT-6, on agy, with a placebo arm; measure which share of the 58 later issues search can find versus new owner wishes; check that it does not increase NEEDS_EVIDENCE over-caution on clean cases.

## Arms (one fresh run; every arm runs agy in an empty sandboxed cwd with the same note that local files and commands are unavailable)

- `B5N` — current /requirements (PT-6 `b5n.md`).
- `PL` — B5N + neutral form paragraph (PT-6 `pl.md`).
- `QB` — structural placebo: B5N + "list up to six missing-fact questions, answer each from the brief alone or mark UNANSWERED; only decision-changing unanswered ones stay as gaps / owner questions". No tools allowed. 626 chars.
- `QS` — same paragraph, but answers come from web search with the URL opened (only the exa MCP is allowed). 629 chars. Local files stay blocked so the arm cannot read today's repos and see the future.

## Data, models, runs

- Real: the 8 PT-6 real tasks (briefs rebuilt from what was known before the original pass; git-ignored, repo is public), judged against their 58 later issues with the PT-6 real judge (neon). 3 runs.
- Synthetic: the 14 PT-6 supersystem cases (10 defect, 4 clean), NPA-1 semantic judge (neon). 3 runs.
- Solver `gemini-4-hydrogen-high`, judges `gemini-4-neon-medium`. Every errored row retried once; still-empty rows dropped.
- Issue labels: each of the 58 later issues labelled 3 times by neon (majority) as BRIEF (follows from the brief), SEARCH (a public web search on the brief's topic would surface it), ASK (a private fact the owner already knew and would answer if asked), NEW (a wish, decision or event that arose later).

## Decision

Adopt QS into /requirements iff all hold:
1. Real tasks: QS − QB `later_hit_rate` Δ > 0 with 95% CI lower bound > 0 (case bootstrap), and QS − B5N Δ > 0 with CI lower bound > 0.
2. Synthetic clean controls: QS readiness_correct (READY) ≥ B5N; synthetic recall Δ ≥ −0.02 and unsupported Δ ≤ +0.01 vs B5N.
3. Real unsupported_rate QS − B5N ≤ +0.02.
Reported, not gating: hit rate on SEARCH-labelled issues per arm, latency and chars, number of URLs cited.
