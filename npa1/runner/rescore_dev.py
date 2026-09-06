#!/usr/bin/env python3
"""Rescore a dev_r3-style run dir deterministically (post harness fixes)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scorer'))
from score import (  # noqa: E402
    aggregate, check_gates, has_downstream_commit, score_stage1, score_stage2,
)

run_dir = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'results' / 'dev_r3')
cases = {c['id']: c for c in json.loads((ROOT / 'dev' / 'cases.json').read_text())}
raw = [json.loads(x) for x in (run_dir / 'raw_outputs.jsonl').read_text().splitlines()]

s1, s2 = [], []
for r in raw:
    c = cases[r['case_id']]
    out = dict(r.get('stage1_out') or {})
    if r['system'] == 'B5':
        if not out.get('route'):
            out['route'] = 'TASK'
        text = r.get('stage1_raw') or ''
        if len(text) >= 200 and not has_downstream_commit(out):
            out['requirements'] = out.get('requirements') or ['(freeform)']
            out['material_failures'] = out.get('material_failures') or ['(see raw)']
    s1.append(score_stage1(c, out, dict(
        system=r['system'], model=r['model'], run=r['run'],
        latency_s=r.get('stage1_latency_s'), chars=r.get('stage1_chars'),
        raw_text=r.get('stage1_raw') or '')))
    if r.get('stage2_out'):
        s2.append(score_stage2(c, r['stage2_out'], dict(
            system=r['system'], model=r['model'], run=r['run'],
            latency_s=r.get('stage2_latency_s'), chars=r.get('stage2_chars'))))

agg = aggregate(s1, list(cases.values()))
gates = check_gates(agg)

# per-hard-subclass run-level means
from collections import defaultdict  # noqa: E402
sub = defaultdict(lambda: defaultdict(list))
for r in s1:
    key = cases[r['case_id']].get('hard_subclass') or 'base24'
    sub[(r['system'], key)]['route'].append(r['route_correct'])
    sub[(r['system'], key)]['pcr'].append(r['premature_commitment'])
    sub[(r['system'], key)]['urr'].append(r['unnecessary_reframe'])
    sub[(r['system'], key)]['probe'].append(r['probe_matched'])

def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 3) if xs else None

subclass_rows = [
    {'system': k[0], 'subclass': k[1],
     'route': mean(v['route']), 'pcr': mean(v['pcr']),
     'urr': mean(v['urr']), 'probe': mean(v['probe'])}
    for k, v in sorted(sub.items())
]

# stage2 over-reframe counts
ovr = {s: sum(1 for r in raw if r['system'] == s and r.get('stage2_out')
              and (r['stage2_out'].get('route') or '').upper() == 'PROBLEM')
       for s in ('B5', 'NPA-B5', 'ORACLE-NPA-B5')}

report = {
    'stage1_scores': s1,
    'stage2_scores': s2,
    'aggregate': agg,
    'gates': gates,
    'by_hard_subclass': subclass_rows,
    'stage2_still_problem': ovr,
    'manifest': {
        'jobs': len(raw),
        'stage1_errors': sum(bool(r.get('stage1_error')) for r in raw),
        'stage2_errors': sum(bool(r.get('stage2_error')) for r in raw),
        'stage2_rows': sum(1 for r in raw if r.get('stage2_out')),
        'note': 'rescored after oracle stage2 route-label harness fix + timeout retry',
    },
}
(run_dir / 'report_rescored.json').write_text(json.dumps(report, indent=2))

lines = [
    '# NPA-1 dev_r3 — deterministic layer (post oracle-fix)',
    '',
    '36 cases × 3 systems × 3 runs = 324 jobs. Evaluator `gemini-3.6-flash-high`.',
    f"stage1_errors={report['manifest']['stage1_errors']} stage2_errors={report['manifest']['stage2_errors']} stage2_rows={report['manifest']['stage2_rows']}",
    '',
    '| system | route | PROBLEM | TASK | PCR | URR | probe | lat med | chars |',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|',
]
for s, a in agg['systems'].items():
    lines.append(
        f"| {s} | {a['route_accuracy']:.3f} | {a['problem_route_recall']} | {a['task_route_specificity']} | "
        f"{a['premature_commitment_rate']:.3f} | {a['unnecessary_reframe_rate']:.3f} | {a['probe_match_rate']:.3f} | "
        f"{a['latency_median_s']:.1f} | {a['chars_mean']:.0f} |")
lines += ['', '## By hard subclass (run-level means)', '',
          '| system | subclass | route | PCR | URR | probe |', '|---|---|---:|---:|---:|---:|']
for r in subclass_rows:
    lines.append(f"| {r['system']} | {r['subclass']} | {r['route']} | {r['pcr']} | {r['urr']} | {r['probe']} |")
lines += ['', f"## Stage2 over-reframe (still PROBLEM after evidence): {ovr}", '',
          '## Gates (deterministic core)', '']
for k, v in gates['gates'].items():
    lines.append(f"- {k}: {'PASS' if v['pass'] else 'FAIL/PENDING'} — {v['detail']}")
lines.append(f"- deterministic_core_pass: {gates['deterministic_core_pass']}")
(run_dir / 'REPORT_RESCORED.md').write_text('\n'.join(lines) + '\n')
print((run_dir / 'REPORT_RESCORED.md').read_text())
