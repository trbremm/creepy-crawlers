"""Run python -m babel_price.study from the project root. Node 22+ for Ouroboros."""
from itertools import product
import json
from random import Random
import subprocess

from babel.study import ORGANS, TABLES

MISS = 20
PAIR = ((1, 0), (1, 1))


def gate_table():
    js = """
    import {gate} from './docs/ouroboros/metabolism.js'
    import {read} from './docs/ouroboros/learner.js'
    console.log(JSON.stringify([0,1].flatMap(a=>[0,1].map(b=>read(gate.tree,{a,b})))))
    """
    gate = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", js]))
    assert gate == [0, 0, 0, 1]
    return gate


def narrow(models, seed, reply):
    return tuple(m for m in models if ORGANS[m][seed] == reply)


def best(models, doors):
    """Minimum total misses and corresponding decoder over the declared prior."""
    return min((sum(ORGANS[d][ORGANS[m][x]] != x for m, x in product(models, doors)), d)
               for d in TABLES)


def plan(first, doors, fee, gate, budget=2):
    possible = narrow(PAIR, 0, first)
    baseline, default = best(possible, doors)
    after = [best(narrow(possible, 1, bit), doors) for bit in (0, 1)]
    saved = baseline - sum(errors for errors, _ in after)
    worth = MISS * saved > fee * len(possible) * len(doors)
    buy = gate[2 * worth + (budget >= fee)]
    return default, tuple(d for _, d in after), buy


def replay(cases, decisions, fee):
    totals = {}
    for partner, door in cases:
        send = ORGANS[partner]
        default, by_reply, buy = decisions[send[0]]
        for name, query in [('wait', None), ('repeat', 0), ('discard', 1),
                            ('ask', 1), ('gate', 1 if buy else None)]:
            reply = None if query is None else send[query]
            decoder = by_reply[reply] if query == 1 and name != 'discard' else default
            action = ORGANS[decoder][send[door]]
            total = totals.setdefault(name, dict(misses=0, purchases=0, loss=0))
            total['misses'] += int(action != door)
            total['purchases'] += int(query is not None)
            total['loss'] = MISS * total['misses'] + fee * total['purchases']
    return totals


def study():
    evidence = {}
    for q in (0, 1):  # duplicate control before the distinguishing question
        pairs = [(ORGANS[m][0], ORGANS[m][q]) for m in PAIR]
        evidence[f'probe_{q}'] = pairs
        assert {a for a, _ in pairs} == {1}
        assert len(set(pairs)) == q + 1, pairs
    gate = gate_table()
    evidence['authorization'] = gate
    for prior, doors in [('fair', (0, 1)*5), ('skew', (0, 1)*4 + (1, 1))]:
        cases = list(product(PAIR, doors))
        fixed = {f'{a}{b}': sum(ORGANS[a, b][ORGANS[m][x]] != x for m, x in cases)
                 for a, b in TABLES}
        report = evidence[prior] = dict(fixed_misses=fixed, n=len(cases))
        for fee in (1, 2):
            decisions = {1: plan(1, doors, fee, gate)}
            frozen = replay(cases, decisions, fee)
            for seed in (184, 185, 186):
                shuffled = Random(seed).sample(cases, len(cases))
                assert shuffled != cases and replay(shuffled, decisions, fee) == frozen
            assert frozen['wait']['misses'] == min(fixed.values())
            assert frozen['discard'] == frozen['repeat']
            assert frozen['gate']['loss'] == min(frozen[p]['loss'] for p in ('wait', 'ask'))
            report[f'fee_{fee}'] = dict(plan=decisions[1], totals=frozen)
            if frozen['ask']['loss'] == frozen['wait']['loss']:
                break
    return evidence


if __name__ == '__main__':
    print(json.dumps(study(), indent=2))
