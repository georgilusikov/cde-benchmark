# PT-8 result — narrow decision-fact search: NOT ADOPTED

`pt8/score.py`: `ADOPT_QSN = false`; all three gates failed.

## Real tasks (8 × 3 runs)

| arm | all later issues | SEARCH issues | ASK issues | unsupported | chars | latency s | URLs |
|---|---:|---:|---:|---:|---:|---:|---:|
| B5N | 0.149 | 0.037 | 0.167 | 0.041 | 15,980 | 78 | 0 |
| QBN (facts from brief only) | 0.147 | 0.074 | 0.233 | 0.042 | 16,154 | 79 | 0 |
| QSN (≤3 decision facts by web search) | 0.217 | 0.333 | 0.233 | 0.178 | 18,285 | 119 | 5 |

QSN − QBN +0.069 [+0.020, +0.122] (passes); QSN − B5N +0.068 [−0.004, +0.157] (CI touches zero: fails). Unsupported +0.137 [+0.069, +0.214] (fails ≤ +0.02). Compared with PT-7's broad search (different run): unsupported fell from 0.33 to 0.18 and URLs from 16 to 5, but SEARCH-issue recall also fell from 0.70 to 0.33.

## Synthetic (14 × 3)

QSN vs B5N: recall −0.024 [−0.071, 0], unsupported −0.024 [−0.085, +0.018], clean-control READY 1/12 vs 3/12 rows. Over-caution not reduced (gate failed).

## Decision

Neither broad (PT-7) nor narrow (PT-8) search passes. Search does surface public facts B5 misses (tax conditions, platform rules), but in both forms it also adds claims the brief does not support, and capping it cuts the benefit about in half. /requirements stays at v62 (B5 + NEG + RD). Search stays a separate, explicit step the owner asks for, not part of the skill.
