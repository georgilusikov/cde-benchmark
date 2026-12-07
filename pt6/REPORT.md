# PT-6 result — system operator step: NOT ADOPTED

`pt6/score.py`: `ADOPT_SO = false` (benefit gate failed; no-harm and no-regression gates passed).

## 1. Supersystem cases (14 new, 3 runs, hydrogen evaluator, neon judge, 0 rows missing after one retry)

| system | requirement recall | unsupported confirmed | readiness correct | mean chars |
|---|---:|---:|---:|---:|
| B5N (current /requirements) | 1.000 | 0.120 | 0.714 | 9,379 |
| SO (+ system operator) | 0.988 | 0.077 | 0.762 | 9,053 |
| PL (+ same-length neutral paragraph) | 0.964 | 0.107 | 0.762 | 7,060 |

SO − PL recall Δ +0.024, 95% CI [0.000, +0.071]: lower bound not > 0, gate fails. Root cause: no headroom. B5N found the planted supersystem defect in all 10 defect cases in every run (recall 1.00, readiness 10/10 BLOCKED), so the set does not discriminate. Side finding for all arms: clean controls are almost never READY (B5N 0/12, SO 2/12, PL 2/12 rows); the evaluator answers NEEDS_EVIDENCE and asks for data the brief does not need (wind, growth forecasts). That over-caution, not missing supersystem reasoning, is the measurable weakness.

## 2. Gold v2 held-out regression (30 cases × 3 runs)

SO vs B5N: recall +0.015 [−0.002, +0.039], unsupported −0.003 [−0.012, +0.004], readiness 1.00 both, chars ratio 0.99. No regression.

## 3. Real-dialogue replay (exploratory, not preregistered)

Eight real past tasks where the owner ran /requirements, found in the local Claude Code history. For each, a brief was rebuilt from what was known before the original pass, and the issues that surfaced later in the same dialogue were listed (58 issues, 18 at supersystem/time level). Briefs and issue lists stay local (`pt6/real/`, git-ignored: the repo is public). Each arm ran 3 times on agy hydrogen; a neon judge marked which later issues each output raised. Aggregate in `pt6/results/real_replay_summary.json`.

| system | later issues raised | supersystem/time later issues raised | unsupported rate |
|---|---:|---:|---:|
| B5N | 0.155 | 0.213 | 0.198 |
| SO | 0.182 | 0.192 | 0.142 |
| PL | 0.115 | 0.167 | 0.141 |

SO − PL all later issues Δ +0.068 [+0.008, +0.151], but SO − B5N +0.027 [−0.070, +0.138]: the gap over PL comes from PL falling below B5N, not from SO rising. On supersystem/time later issues SO is not better than B5N (−0.021). Stable (≥2/3 runs) extra hits of SO over B5N: two in one task (an area inconsistency, project duration) and one concern in another task that the owner later rejected as a false alarm; B5N had one stable hit SO lost. Most later issues were new owner wishes or facts that were not in the brief at the time, so no prompt step could have found them.

## Decision

Keep /requirements as is (B5 + NEG + RD). Do not add the system-operator paragraph. Next hard-case work should target clean-control over-caution (NEEDS_EVIDENCE on determined decisions).

Limits: 14 synthetic cases by one author; real replay is 8 tasks with briefs rebuilt by a model from transcripts and an uncalibrated judge; one evaluator model.
