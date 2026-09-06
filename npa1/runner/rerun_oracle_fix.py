#!/usr/bin/env python3
"""Re-run affected cells after harness fix and merge into dev_r3.

1. All ORACLE-NPA-B5 jobs (stage2 route label bug).
2. The one B5 timeout job (dev_mm_support_hire run 1).
Merges rows back into results/dev_r3/raw_outputs.jsonl (backup kept).
"""
from __future__ import annotations

import json
import shutil
import sys
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runner'))
from run import run_one, route_missing  # noqa: E402

D = ROOT / 'results' / 'dev_r3'
cases = {c['id']: c for c in json.loads((ROOT / 'dev' / 'cases.json').read_text())}
raw = [json.loads(x) for x in (D / 'raw_outputs.jsonl').read_text().splitlines()]

# backup
shutil.copy(D / 'raw_outputs.jsonl', D / 'raw_outputs_pre_oracle_fix.jsonl')

jobs = []
for r in raw:
    if r['system'] == 'ORACLE-NPA-B5':
        jobs.append({'case': cases[r['case_id']], 'system': r['system'], 'run': r['run']})
    elif r.get('stage1_error') or (r['system'] == 'B5' and r['case_id'] == 'dev_mm_support_hire' and r['run'] == 1):
        jobs.append({'case': cases[r['case_id']], 'system': r['system'], 'run': r['run']})

print(json.dumps({'rerun_jobs': len(jobs)}), flush=True)
with ThreadPoolExecutor(max_workers=8) as ex:
    new_rows = [f.result() for f in as_completed([ex.submit(run_one, j, 'agy', 'gemini-3.6-flash-high') for j in jobs])]

idx = {(r['case_id'], r['system'], r['run']): i for i, r in enumerate(raw)}
replaced = 0
for nr in new_rows:
    k = (nr['case_id'], nr['system'], nr['run'])
    if k in idx:
        raw[idx[k]] = nr
        replaced += 1
    else:
        raw.append(nr)

raw.sort(key=lambda r: (r['case_id'], r['run'], r['system']))
(D / 'raw_outputs.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in raw))
print(json.dumps({
    'replaced': replaced,
    'total': len(raw),
    'errors': sum(bool(r.get('stage1_error')) for r in raw),
    'oracle_stage2': sum(1 for r in raw if r['system'] == 'ORACLE-NPA-B5' and r.get('stage2_out')),
    'oracle_stage2_still_problem': sum(
        1 for r in raw
        if r['system'] == 'ORACLE-NPA-B5' and r.get('stage2_out')
        and (r['stage2_out'].get('route') or '').upper() == 'PROBLEM'
    ),
}))
