"""Run python -m pandora.moire_head [11 29 47]."""
import json
import sys
from mendel import curved_inquiry as genome
from .curved_inquiry import run, SEEDS, BOOK, score, digest


def trial(seed, capture=None):
    specs = dict(fixed=genome.write(seed, 25, 80), pair=genome.reader(seed,'pair'),
                 direct=genome.reader(seed,'direct'))
    boards = {k:genome.grow(g) for k,g in specs.items()}
    trained = {k:run(b,[dict(lessons=24000)])[0]['state'] for k,b in boards.items()}
    if capture is not None:
        capture(boards["pair"], trained["pair"])
    rows = {}
    for kind, state in trained.items():
        modes = ['native']
        if kind == 'pair':
            modes += ['fixed','common','single','reverse','slip','direct']
        if kind == 'fixed':
            modes += ['pair']
        jobs = [dict(saved=state,opts={} if mode=='native' else dict(reader=mode)) for mode in modes]
        result = run(boards[kind],jobs)
        assert run(boards[kind],jobs[:1])[0] == result[0]
        if kind == 'pair':
            assert result[0] == result[2]
            assert result[1] == result[3]
        rows[kind] = dict(digest=digest(state), births=len(state['births']),
                          root=state['nodes'][0]['angle'],
                          exams={key:dict(**score(a['rows'],BOOK),**a['audit'],rows=a['rows'])
                                 for key,a in zip(modes,result)})
    return dict(seed=seed, schools=rows)


if __name__ == '__main__':
    for s in map(int,sys.argv[1:] or SEEDS):
        print(json.dumps(trial(s), allow_nan=False),flush=True)
