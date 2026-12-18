"""Genesis R1. Live Chronos, hidden interventions and an offline examiner."""
import hashlib
import json
from pathlib import Path
import subprocess

from mendel import inquiry

ROOT = Path(__file__).resolve().parents[1]
GOAL = "Can the animal distinguish its own motion from external motion?"
SEEDS = (907, 911, 919)
FILES = ['pandora/selfhood.mjs'] + ['volumes/'+name+'.mjs' for name in
         ('voice', 'reafference', 'proprioception', 'synchrony', 'inquiry')]


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def worker(card, seed, ticks, start=None, exam=False):
    request = dict(board=inquiry.grow(card), seed=seed, ticks=ticks, start=start, exam=exam)
    cmd = ['node', '--permission', *['--allow-fs-read='+f for f in FILES], FILES[0]]
    raw = subprocess.check_output(cmd, input=json.dumps(request, allow_nan=False).encode(),
                                  cwd=ROOT, timeout=600)
    result = json.loads(raw)
    if result['attempts']:
        raise ValueError('hive attempt')
    return result


def score(moves, emitted, n=1152, lag=1):
    targets = {(t+lag, k) for t, k, _ in moves if t+lag < n}
    reports = set(map(tuple, emitted))
    silent = set(range(n)) - {t for t, _ in targets}
    return dict(expected=len(targets), hits=len(targets & reports),
                missed=len(targets-reports), extra=len(reports-targets),
                silent=len(silent), false_ticks=len(silent & {t for t, _ in reports}),
                right_censored=len(moves)-len(targets))


def grade(report):
    scores = {}
    for name in ('baseline', 'adapted', 'locked', 'returning'):
        a = report[name]
        moves = a['active']['moves']
        if not moves:
            raise ValueError('no active opportunities')
        scores[name] = {k: score(moves if k == 'passive' else v['moves'] if k == 'extra' else [],
                                 v['events']) for k, v in a.items()}
        for k in ('blocked', 'active', 'rest'):
            scores[name][k+'_negative'] = score(a[k]['moves'] if k == 'blocked' else [],
                                                a[k]['negative'])
    scores['curiosity'] = {k: dict(score(v['moves'], v['reports'], lag=28),
                                   probes=len(v['probes'])) for k, v in report['curiosity'].items()}
    return scores


def study(request, out, replay=False):
    if request != GOAL:
        raise ValueError('wrong question')
    folder = Path(out)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (str(name)+'.json')
        if replay:
            if digest(json.loads(path.read_bytes())) != digest(data):
                raise ValueError('restart drift '+str(name))
        else:
            path.write_text(json.dumps(data, allow_nan=False, separators=(',', ':'))+'\n', encoding='utf8')

    card = inquiry.write()
    record('request', dict(request=request, operation='pandora/selfhood.py', body='Lab',
                           seeds=SEEDS, board=digest(inquiry.grow(card)), supplier='f432d933',
                           split=1500, gain=2, exposure=3600, ticks=1152))
    record('genome', card)
    scores = {}
    for seed in SEEDS:
        if replay:
            result = worker(card, seed, 3000, exam=True)
            moves = result['training']['moves']
        else:
            half = worker(card, seed, 1500)
            result = worker(card, seed, 1500, half['checkpoint'], True)
            moves = half['training']['moves']+[[t+1500,k,v] for t,k,v in result['training']['moves']]
        record(seed, dict(birth_moves=moves, checkpoint=digest(result['checkpoint']),
                          attempts=result['attempts'], report=result['report']))
        scores[str(seed)] = grade(result['report'])
    record('scores', scores)
    return {s: {k: (v['active']['extra'], v['passive']['hits'], v['blocked_negative']['hits'])
                for k, v in rows.items() if k != 'curiosity'} for s, rows in scores.items()}


def grow(request, out):
    return study(request, out)


def verify(folder):
    return study(GOAL, folder, True)
