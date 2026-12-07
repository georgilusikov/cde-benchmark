# PT-8 — Narrow search: only external facts the decision depends on, no new requirements

Frozen before any PT-8 evaluator call. Owner, 2026-12-07, approving the PT-7 follow-up: search only decision-changing facts (rates, laws, platform rules), keep them in their own section with URLs, add no requirement the brief does not motivate. Same controls as PT-7.

## Arms (same harness as PT-7: empty sandboxed cwd, note that local files and commands are unavailable; only QSN may call the exa web-search MCP)

- `B5N` — current /requirements.
- `QBN` — structural placebo: name at most three decision-changing external facts, answer each from the brief alone or mark UNANSWERED, EXTERNAL FACTS section, same "never add a requirement only because a source recommends a practice" rule. No tools. 651 chars.
- `QSN` — same, answered by web search with URLs. 613 chars.

Data, models, runs, judges, retries, issue labels: exactly as PT-7 (8 real tasks with their 58 labelled later issues; 14 PT-6 synthetic cases; hydrogen solver; neon judges; 3 runs; one retry).

## Decision (`pt8/score.py`)

Adopt QSN into /requirements iff all hold:
1. Real: QSN − QBN `later_hit_rate` Δ > 0 with 95% CI lower bound > 0, and QSN − B5N Δ > 0 with CI lower bound > 0.
2. Synthetic: QSN clean-control READY rate ≥ B5N; recall Δ ≥ −0.02; unsupported Δ ≤ +0.01 vs B5N.
3. Real unsupported_rate QSN − B5N ≤ +0.02.
Reported: SEARCH-labelled issue hit rate, chars, latency, URLs, and PT-7 QS numbers for comparison (different run).
