"""Refs #817. Run python -B -m pandora.moire_pairing from the root."""
from collections import Counter
import json
from pathlib import Path
from .moire_head import trial, run, digest, SEEDS
from .test_moire_head import sweep

# Each phase occurs once on each carrier per arm. Static throughout each exam.
OFFSETS = [-1.4, -1.0, -.6, -.2, .2, .6, 1., 1.4]
SHUFFLE = [3, 5, 0, 7, 1, 6, 2, 4]


def compare(ref):
    captured = []
    baseline = trial(ref['seed'], lambda board, state: captured.append((board, state)))
    assert baseline == ref
    (board, state), = captured
    contacts = [n['weights'] for n in state['nodes']]
    assert digest(state) == ref['schools']['pair']['digest']
    shifts = [(x, x) for x in OFFSETS] + [(x, OFFSETS[j]) for x, j in zip(OFFSETS, SHUFFLE)]
    assert sorted(SHUFFLE) == list(range(8))
    jobs = [dict(saved=state, opts=dict(reader='pair', phaseShift=shift)) for shift in shifts]
    exams = run(board, jobs)
    assert run(board, [jobs[0], jobs[8]]) == [exams[0], exams[8]]
    rows = []
    for index, (shift, exam) in enumerate(zip(shifts, exams, strict=True)):
        assert [n['weights'] for n in exam['state']['nodes']] == contacts
        if index < 8:
            assert exam == exams[0]
            ref_exam = ref['schools']['pair']['exams']['native']
            assert exam['rows'] == ref_exam['rows']
            assert all(ref_exam[k] == v for k, v in exam['audit'].items())
        rows.append(dict(shift=shift, **exam['audit'], rows=exam['rows'],
                         correct=sum(i == a for i, (_, a) in enumerate(exam['rows'])),
                         touches=sum(len(path) for path, _ in exam['rows'])))
    return dict(seed=ref['seed'], state=digest(state), contacts=digest(contacts),
                matched=rows[:8], scrambled=rows[8:])


if __name__ == '__main__':
    original = json.loads(Path('results/2026-12-18/1920-moire-head.json').read_bytes())
    assert [r['seed'] for r in original] == list(SEEDS)
    counts = sweep()
    out = []
    for ref in original:
        out.append(compare(ref))
        print(ref['seed'], flush=True)
    for k in ('matched', 'scrambled'):
        group = [r for s in out for r in s[k]]
        print(k, {a: sum(r[a] for r in group) for a in ('correct','contexts','lost','crossed','touches')},
              Counter(len(path) for r in group for path, _ in r['rows']))
    path = Path('results/2026-12-19/1325-moire-pairing.json')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(dict(sweep=counts, exams=out), indent=1)+'\n')
