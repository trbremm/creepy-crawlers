"""Run python -B -m pandora.genesis_capacity. Offline #347 supplier check."""
import json
from copy import deepcopy
from .sensory_gland import genome, batch, measure, digest


def trial(seed, active):
    board = genome.grow(genome.sensitive(seed))
    env = dict(active=active, lessons=128)
    native = batch(board, [env])[0]['state']
    ticks = [row[0] for row in native['births']]
    arms = dict(dormant=dict(dormant=ticks), root=dict(root=True),
                shuffled=dict(schedule=ticks, donors=native['births']))
    runs = batch(board, [dict(**env, opts=opts) for opts in arms.values()])
    states = dict(native=native)
    states.update({k: r['state'] for k, r in zip(arms, runs, strict=True)})
    for name in ('dormant', 'shuffled'):
        assert ticks == [row[0] for row in states[name]['births']]
    bank = states['dormant']
    assert len(bank['nodes']) + sum(len(x or []) for x in bank['reserve']) == 161
    assert len(states['root']['nodes']) == 1
    # Block passage past the root in an isolated evaluation copy only.
    cut = deepcopy(native)
    cut['nodes'][0].pop('children', None)
    tests = dict(**states, cut=cut)
    jobs = [dict(active=active, saved=s, offset=0.17) for s in tests.values()]
    rows = batch(board, jobs)
    assert batch(board, [jobs[0]])[0] == rows[0]
    scores = {k: dict(**measure(r['rows'], active), checkpoint=digest(tests[k]),
                      actions=''.join(str(a) for a, _ in r['rows']))
              for k, r in zip(tests, rows, strict=True)}
    return dict(seed=seed, active=active, ticks=ticks, scores=scores)


if __name__ == '__main__':
    print(json.dumps([trial(s, a) for s in (101, 211, 307) for a in (0, 2)],
                     indent=2))
