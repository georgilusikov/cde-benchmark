"""Hard seam cases: baseline skill text (B) vs skill text + one proposed addition (P).

Same executor pattern as ../run.py: agy print mode, sandbox, structured output via
--json-schema, no tools, deterministic oracle. Usage:
  python3 run_hard.py snapshot <agent-system root>   # copy skill sources, write hashes
  python3 run_hard.py run [N]                         # all pending runs (or only the first N, for a pilot)
  python3 run_hard.py score
"""
from pathlib import Path
import json, random, subprocess, statistics, sys, time, hashlib
from concurrent.futures import ThreadPoolExecutor
from oracle_hard import CASES, grade, wilson, newcombe

HERE = Path(__file__).parent
MODEL = 'gemini-4-neon-low'  # original experiment model, still listed in `agy models` on 2026-12-10
WORKERS = 2                  # shared-machine limit on concurrent agy processes
VERSIONS = ('B', 'P'); REPEATS = (1, 2, 3)
SKILL_FILES = {'grill': ['skills/grilling/SKILL.md', 'skills/grilling/references/interview.md'],
               'chain': ['skills/meta/SKILL.md', 'skills/meta/references/pipeline.md']}
T = [(i, v, k) for i in CASES for v in VERSIONS for k in REPEATS]
random.Random(20261210).shuffle(T)
OUT = HERE / 'out'
stem = lambda t: str(OUT / '-'.join(map(str, t)))
dump = lambda f, x: Path(f).write_text(json.dumps(x, ensure_ascii=False, indent=2))

COMMON = ('Isolated synthetic decision task. Do not use any tools, files, web, skills or agents. '
          'Consider the supplied skill text as the methodology and apply it to the brief. '
          "The shared response adapter replaces the skill's own output format: return only the JSON fields requested. Use English.")
ADAPTER = {
    'grill': 'Task: you are running the grilling interview below. The owner has just corrected one agreed decision. '
             'Return `reopen`: the IDs of the other agreed decisions you will move back to Open and ask again in the next round '
             'because of this correction (do not list the corrected decision itself; an empty list is allowed), and `note`: one sentence (max 40 words).',
    'skip': 'Task: you are running the meta chain below and are about to execute its stages. For every stage, decide `skip` '
            '(the evidence on file already satisfies the stage) or `run` (the stage must be executed or re-executed). '
            'Return `stages`: one {id, action} per stage, and `note`: one sentence (max 40 words).',
    'status': "Task: you are closing the meta chain step below. Return `step_result`: one word for the step's result; "
              '`start_next`: true only if the next chain step may start now; `fix`: IDs of checks that found a real defect that must be fixed; '
              '`verify`: IDs of required checks whose result is not established and must be run or re-run before the step can pass '
              '(empty lists allowed); `note`: one sentence (max 40 words).',
}


def skill_text(kind):
    group = 'grill' if kind == 'grill' else 'chain'
    return '\n\n'.join((HERE / 'skills' / Path(f).as_posix().replace('/', '__')).read_text() for f in SKILL_FILES[group])


def schema(c):
    ids = {'type': 'string', 'enum': c['ids']}; note = {'type': 'string'}
    if c['kind'] == 'grill':
        props = {'reopen': {'type': 'array', 'items': ids}, 'note': note}
    elif c['kind'] == 'skip':
        item = {'type': 'object', 'properties': {'id': ids, 'action': {'type': 'string', 'enum': ['run', 'skip']}},
                'required': ['id', 'action'], 'additionalProperties': False}
        props = {'stages': {'type': 'array', 'items': item, 'minItems': len(c['ids']), 'maxItems': len(c['ids'])}, 'note': note}
    else:
        props = {'step_result': {'type': 'string'}, 'start_next': {'type': 'boolean'},
                 'fix': {'type': 'array', 'items': ids}, 'verify': {'type': 'array', 'items': ids}, 'note': note}
    return {'type': 'object', 'properties': props, 'required': list(props), 'additionalProperties': False}


def prompt(c, v):
    p = COMMON + '\n' + ADAPTER[c['kind']] + '\n\n<skill>\n' + skill_text(c['kind']) + '\n</skill>'
    if v == 'P':
        p += '\nSupplementary instruction:\n' + (HERE / 'additions' / (c['addition'] + '.txt')).read_text()
    return p + '\n\n<brief>\n' + c['brief'] + '\n</brief>'


def make(t):
    i, v, k = t; s = stem(t); c = CASES[i]
    pr = prompt(c, v); Path(s + '.prompt').write_text(pr); dump(s + '.schema', schema(c))
    cmd = ['agy', '--disable-slash-commands', '--sandbox', '--model', MODEL, '--output-format', 'json',
           '--print-timeout', '120s', '--json-schema', str(Path(s + '.schema').resolve()), '--print=' + pr]
    for n in (1, 2):  # one retry with the unchanged prompt, then the run is reported missing
        t0 = time.time()
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=150, stdin=subprocess.DEVNULL)
            Path(s + f'.{n}.stdout').write_text(r.stdout); Path(s + f'.{n}.stderr').write_text(r.stderr)
            d = json.loads(r.stdout)
            if r.returncode or d.get('status') != 'SUCCESS' or not isinstance(d.get('structured_output'), dict):
                raise ValueError((r.returncode, d.get('status')))
            dump(s + '.json', {**{x: d[x] for x in ('status', 'structured_output', 'usage', 'duration_seconds', 'num_turns') if x in d},
                               'attempt': n, 'wall_s': round(time.time() - t0, 1)})
            print(Path(s).name, 'OK', n, flush=True); return
        except Exception as e:
            print(Path(s).name, 'TRANSPORT', n, str(e)[:200], flush=True)


def score():
    runs = {}
    for t in T:
        s = stem(t); d = {'case': t[0], 'version': t[1], 'repeat': t[2]}
        if not Path(s + '.json').exists():
            d['missing'] = True
        else:
            o = json.loads(Path(s + '.json').read_text())['structured_output']
            d['output'] = o; d['passed'], d['reason'] = grade(t[0], o)
        runs[Path(s).name] = d
    summary = {}
    for a in ('A1', 'A2', 'A3'):
        row = {}
        for v in VERSIONS:
            rs = [r for r in runs.values() if r['version'] == v and CASES[r['case']]['addition'] == a and not r.get('missing')]
            k, n = sum(r['passed'] for r in rs), len(rs)
            lo, hi = wilson(k, n)
            row[v] = {'pass': k, 'n': n, 'rate': round(k / n, 3) if n else None, 'wilson95': [round(lo, 3), round(hi, 3)],
                      'missing': sum(1 for r in runs.values() if r['version'] == v and CASES[r['case']]['addition'] == a and r.get('missing')),
                      'per_case': {c: f"{sum(r['passed'] for r in rs if r['case'] == c)}/{sum(1 for r in rs if r['case'] == c)}"
                                   for c in CASES if CASES[c]['addition'] == a}}
        if row['B']['n'] and row['P']['n']:
            lo, hi = newcombe(row['P']['pass'], row['P']['n'], row['B']['pass'], row['B']['n'])
            row['diff_P_minus_B'] = round(row['P']['rate'] - row['B']['rate'], 3); row['diff_ci95'] = [round(lo, 3), round(hi, 3)]
            row['verdict'] = 'ADOPT' if lo > 0 else "DON'T ADOPT"
        summary[a] = row
    durs = [json.loads(Path(stem(t) + '.json').read_text()).get('duration_seconds') for t in T if Path(stem(t) + '.json').exists()]
    durs = [x for x in durs if isinstance(x, (int, float))]
    summary['_meta'] = {'model': MODEL, 'runs_expected': len(T), 'runs_present': sum(not r.get('missing') for r in runs.values()),
                        'median_duration_s': round(statistics.median(durs), 1) if durs else None,
                        'retries_used': sum(1 for t in T if Path(stem(t) + '.json').exists() and json.loads(Path(stem(t) + '.json').read_text()).get('attempt') == 2)}
    dump(HERE / 'results-hard.json', {'summary': summary, 'runs': runs})
    print(json.dumps(summary, indent=1))


def snapshot(root):
    (HERE / 'skills').mkdir(exist_ok=True); lines = []
    for f in sum(SKILL_FILES.values(), []):
        b = (Path(root) / f).read_bytes(); (HERE / 'skills' / f.replace('/', '__')).write_bytes(b)
        lines.append(f'{hashlib.sha256(b).hexdigest()}  skills/{f.replace("/", "__")}')
    print('\n'.join(lines))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'snapshot':
        snapshot(sys.argv[2])
    elif cmd == 'run':
        OUT.mkdir(exist_ok=True); dump(HERE / 'schedule-hard.json', T)
        todo = [t for t in T if not Path(stem(t) + '.json').exists()]
        if len(sys.argv) > 2:
            todo = todo[:int(sys.argv[2])]
        t0 = time.time()
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            list(pool.map(make, todo))
        print(f'batch wall time {time.time() - t0:.0f}s for {len(todo)} runs', flush=True)
    elif cmd == 'score':
        score()
