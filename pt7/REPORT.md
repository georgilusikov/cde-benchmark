# PT-7 result — ask-and-search step: NOT ADOPTED as written; search signal is real

`pt7/score.py`: `ADOPT_QS = false`. Gate 1 (real benefit) passed; gates 2 (synthetic no-harm / over-caution) and 3 (real unsupported) failed.

## What the 58 later issues were (neon, 3-run majority)

NEW (wish, decision or event that arose later) 39 · ASK (private fact the owner already knew) 8 · BRIEF (in the brief) 6 · SEARCH (public web search would surface it) 5. So at most ~9% of what surfaced later was findable by search, ~14% by asking the owner, ~67% could not be known at the time.

## Real tasks (8 tasks × 3 runs)

| arm | all later issues | SEARCH issues | ASK issues | unsupported rate | chars | latency s | URLs |
|---|---:|---:|---:|---:|---:|---:|---:|
| B5N | 0.139 | 0.037 | 0.133 | 0.061 | 15,656 | 77 | 0 |
| PL | 0.120 | 0.000 | 0.083 | 0.049 | 12,310 | 82 | 0 |
| QB (questions, brief only) | 0.105 | 0.000 | 0.117 | 0.045 | 17,269 | 84 | 0 |
| QS (questions + web search) | 0.197 | 0.704 | 0.100 | 0.327 | 23,060 | 146 | 16 |

QS − QB all issues +0.092 [+0.042, +0.143]; QS − B5N +0.058 [+0.004, +0.114]. The gain is all on SEARCH issues (raised in 11 of 15 runs vs 1 for B5N): tax-rate verification and its residence condition (3/3 runs each), platform ranking rules (3/3), legal pages, an IFC toolchain. The questions themselves without search (QB) add nothing. ASK issues do not improve: a question to the owner only helps if someone answers it.

## Cost: scope creep from search

Unsupported confirmed claims rise from 0.06 to 0.33 on real tasks and from 0.09 to 0.33 on the 14 synthetic cases; synthetic recall −0.024. Judge rationales show QS turning general web best practice (Retry-After handling, icing gates, wind planning) into requirements the brief does not need, and once a false BLOCKED on a clean case. Part of the rise is the judge counting web-sourced facts as "not in the brief", but the sampled cases are mostly genuine scope creep. Over-caution on clean controls is unchanged: READY in 0/12 rows for B5N, QB and QS.

## Decision and next step

Do not add the step as written. A narrower variant is worth one more test: search only to settle facts the decision hinges on (rates, legal conditions, platform rules), put found facts in their own section with URLs, and forbid new requirements that the brief does not motivate.
