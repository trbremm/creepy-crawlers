"""Audit #186. Freeze reset-only JS proposals before Python scores any of them."""
import json
from pathlib import Path
import subprocess

from ouroboros.check import prepare, product, reference


def audit(world, state_swap=0, action_swap=0):
    data = json.loads(subprocess.check_output([
        'node', Path(__file__).with_name('propose.mjs'),
        str(world), str(state_swap), str(action_swap)]))
    # Python keeps canonical state labels and independently permutes the inputs.
    target = sum((2*q1+y) * 4**(2*q+x) for q in range(2) for x in range(2)
                 for q1, y in [reference(world, q, x ^ action_swap)])
    results = {}
    for arm, proposal in data.items():
        table = proposal['table']
        result = product(target, 0, lambda q, x: table[q][x])
        for digit in (False, True):
            start, step, _ = prepare(json.dumps(proposal['cells']), digit)
            assert product(target, start, step) == result
        for word, lamp in proposal['probes']:
            q = 0
            for x in word:
                q, y = reference(target, q, int(x))
            assert y == lamp
        results[arm] = result
    assert 'edges' in results['restored']
    print(world, state_swap, action_swap, results)
    return data, results


def main():
    for world in range(256):
        proposals, results = audit(world)
        if 'first' in results['withheld']:
            break
    else:
        raise AssertionError('no counterexample')
    assert world == 3
    for s, a in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        data, verdicts = audit(world, s, a) if s or a else (proposals, results)
        error = dict(first=str(a)*2, expected=0, actual=1)
        assert verdicts['cut'] == verdicts['withheld'] == error
        assert data['withheld']['reps'] == ['']
        assert data['restored']['reps'] == ['', str(a)]
        if not s and not a:
            for arm in ['withheld', 'restored']:
                print(arm, data[arm])


if __name__ == '__main__':
    main()
