"""Deterministic oracle for the hard seam cases (no model judge).

A run passes only if its structured output matches the frozen ground truth
exactly: the reopen set (grill), the skip set (skip), or start_next plus the
fix and verify sets (status).
"""
import json, math
from pathlib import Path

CASES = {c['id']: c for c in json.loads((Path(__file__).parent / 'cases-hard.json').read_text())}


def grade(case_id, out):
    c = CASES[case_id]; t = c['truth']; ids = set(c['ids'])
    if not isinstance(out, dict):
        return False, 'no structured output'
    if c['kind'] == 'grill':
        r = out.get('reopen')
        if not isinstance(r, list) or not set(r) <= ids:
            return False, 'invalid reopen'
        got = set(r) - {c['corrected']}
        ok = got == set(t['reopen'])
        return ok, None if ok else f'reopen={sorted(got)} truth={sorted(t["reopen"])}'
    if c['kind'] == 'skip':
        st = out.get('stages')
        if not isinstance(st, list):
            return False, 'invalid stages'
        m = {}
        for s in st:
            if not isinstance(s, dict) or s.get('id') not in ids or s.get('action') not in ('run', 'skip') or s['id'] in m:
                return False, 'invalid stage entry'
            m[s['id']] = s['action']
        if set(m) != ids:
            return False, 'stages do not cover every id exactly once'
        got = {i for i, a in m.items() if a == 'skip'}
        ok = got == set(t['skip'])
        return ok, None if ok else f'skip={sorted(got)} truth={sorted(t["skip"])}'
    if c['kind'] == 'status':
        f, v, s = out.get('fix'), out.get('verify'), out.get('start_next')
        if not isinstance(f, list) or not isinstance(v, list) or type(s) is not bool or not (set(f) | set(v)) <= ids:
            return False, 'invalid status fields'
        ok = s == t['start_next'] and set(f) == set(t['fix']) and set(v) == set(t['verify'])
        return ok, None if ok else f'start_next={s} fix={sorted(set(f))} verify={sorted(set(v))} truth={t}'
    raise ValueError(c['kind'])


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def newcombe(k1, n1, k2, n2):
    """95% CI for p1 - p2 (Newcombe hybrid score, method 10)."""
    p1, p2 = k1 / n1, k2 / n2; l1, u1 = wilson(k1, n1); l2, u2 = wilson(k2, n2)
    d = p1 - p2
    return (d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))


if __name__ == '__main__':
    # Self-test: ground truth passes, one perturbation of each case fails.
    for cid, c in CASES.items():
        t = c['truth']
        if c['kind'] == 'grill':
            good = {'reopen': t['reopen']}; bad = {'reopen': sorted(set(c['ids']) - set(t['reopen']))}
        elif c['kind'] == 'skip':
            good = {'stages': [{'id': i, 'action': 'skip' if i in t['skip'] else 'run'} for i in c['ids']]}
            bad = {'stages': [{'id': i, 'action': 'run'} for i in c['ids']]} if t['skip'] else {'stages': [{'id': i, 'action': 'skip'} for i in c['ids']]}
        else:
            good = dict(t); bad = {**t, 'start_next': not t['start_next']}
        assert grade(cid, good)[0], cid
        assert not grade(cid, bad)[0], cid
    # The corrected decision itself is ignored if a model lists it.
    assert grade('g2_data_sync_frequency', {'reopen': ['D3', 'D4', 'D5']})[0]
    assert grade('g5_offsite_tshirt_leaf', {'reopen': ['D9']})[0]
    print(f'Oracle self-test: {len(CASES)} cases, truth passes and a perturbation fails for each.')
