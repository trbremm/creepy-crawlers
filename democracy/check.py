"""Exhaustive small-shelf replay with a separate parts-based oracle."""
from itertools import combinations
from functools import lru_cache
import json

from .council import BASE, Need, collect, decide, pool, verify


def run():
    needs = collect()
    parts = sorted(set().union(*(n.requires for n in needs)) - BASE)
    assert len(needs) == 4 and len(parts) == 7
    members = sorted(pool(needs))

    @lru_cache(None)
    def compiled(plan):
        return verify(BASE.union(plan), members)

    plans = [p for size in range(len(parts)+1) for p in combinations(parts, size)]
    assert not compiled(())
    total = losses = 0
    first = None
    for double in [None, *parts]:
        prices = {p: 1 + (p == double) for p in parts}
        for budget in range(8):
            def cost(p):
                return sum(prices[i] for i in p)
            best = min((p for p in plans if cost(p) <= budget),
                       key=lambda p: (-len(compiled(p)), cost(p), p))
            flat = decide(needs, budget, prices)
            assert tuple(flat['buy']) == best and flat['served'] == compiled(best)
            assert cost(best) + flat['left'] == budget
            for mask in range(7):
                groups = [[needs[0]], []]
                for i, n in enumerate(needs[1:]):
                    groups[0 if mask & (1 << i) else 1].append(n)
                assert decide(groups, budget, prices) == flat
                assert decide([[groups], needs[0]], budget, prices) == flat
                proposals = [decide(g, budget, prices)['buy'] for g in groups]
                allowed = set().union(*proposals)
                limited = decide(groups, budget, prices, allowed=allowed)
                assert compiled(tuple(limited['buy'])) == limited['served']
                total += 1
                if len(limited['served']) < len(flat['served']):
                    losses += 1
                    if first is None:
                        first = dict(double=double, budget=budget, groups=[sorted(pool(g)) for g in groups],
                                     proposals=proposals, restricted=limited['served'], pooled=flat)

    unit = dict.fromkeys(parts, 1)
    urgent = [Need(n.member, n.requires, 4 if n.member == 'curiosity' else 1) for n in needs]
    choice = decide(urgent, 4, unit)
    assert choice['served'] == ['curiosity'] and compiled(tuple(choice['buy'])) == choice['served']
    assert len(decide(needs, 4, unit)['served']) == 3
    owned = BASE.union(choice['buy'])
    follow = decide(urgent, 1, unit, owned)
    assert follow['served'] == ['investigate']
    assert verify(owned.union(follow['buy']), members) == ['curiosity', 'investigate']
    print(json.dumps(dict(cases=total, losses=losses, shelves=compiled.cache_info().currsize,
                          first=first, urgent=choice, follow=follow), indent=2))


if __name__ == '__main__':
    run()
