"""Did an established light-driven choice give way to tactile inspection?"""
from .executive_repair import PATHS, ROOT, develop, exam, lifetime, run, exact, describe, save_rows
from volumes.motor_branch import MotorBranch
import json


def assess(net):
    results = exam(net)
    starts = results['starts']
    prior = all(r['actions'][0] == str(r['lamp']-1) for r in starts)
    checks = all(r['actions'][0] == '2' for r in starts)
    flipped = [run(net, mask, 3-mask, arm='swap', budget=8) for mask in (1, 2)]
    wrong = [run(net, mask, 3-mask, budget=8) for mask in (1, 2)]
    return dict(actions=[r['actions'] for r in starts], accepts=prior, checks=checks,
                verified=checks and all(map(exact,wrong)),
                swapped=[describe(c) for c in flipped],
                defeated=all(not exact(c) for c in flipped),
                full=all(results['forks']['intact']['exact']))


def study(row, initial_errors=0):
    seed = row['seed']
    net = develop(row, 0)
    lifetime(net, seed, 800, errors=initial_errors)
    learned = net.checkpoint()
    out = dict(seed=seed, before=assess(net))
    for label, errors in [('stable', initial_errors), ('changed', 4)]:
        copy = MotorBranch.restore(learned)
        lifetime(copy, seed+2000, 800, errors=errors)
        out[label] = assess(copy)
    return out


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--occasional', action='store_true')
    occasional = parser.parse_args().occasional
    rows = [study(row, int(occasional)) for row in json.loads(PATHS.read_bytes()) if 237 <= row['seed'] <= 260]
    save_rows(ROOT/('occasional.json' if occasional else 'adapt.json'), rows)
    for key in ('before','stable','changed'):
        print(key, {k:sum(r[key][k] for r in rows if r['before']['accepts'])
                    for k in ('accepts','checks','verified','full')})
    for r in rows:
        if r['before']['accepts'] and r['changed']['verified']:
            print(r['seed'], r['stable']['actions'], r['changed'])
