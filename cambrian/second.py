"""Reversible workflow change and two-resource test. python -m cambrian.second"""
import json
from itertools import product
from .boards import permit, transact, poll, read
from .replay import RIVALS, cases, sign, BLIND
from .inquiry import Scientist


def separate():
    for cost, (rows, truth) in enumerate(cases(3), 1):
        predictions = dict(keyed=truth, plain=sign(sum(map(sum,rows))),
                           local=sign(sum(sign(sum(r)) for r in rows)))
        if len(set(predictions.values())) == 3:
            break
    else:
        raise AssertionError("exhausted")
    answers = {}
    for name, words in RIVALS.items():
        answers[name] = read(poll(words,3), *rows)
        assert Scientist(tuple(RIVALS)).observe(predictions, answers[name]) == (name,)
    return dict(panels_examined=cost, rows=rows, observed=answers)


def boundary():
    b = permit()
    old = transact(b,"claim")["token"]
    b.reset()
    new = transact(b,"claim")["token"]
    result = transact(b,"cancel",1,old)
    assert old == new and result["owner"] == 0
    # Actor A emits twice, B once. Keep the two deliveries fixed.
    poller = poll(BLIND,3)
    actor = read(poller,(1,0,0),(1,0,0),(0,0,-1))
    event = read(poller,(1,0,0),(0,1,0),(0,0,-1))
    assert (actor,event) == (0,1)
    return dict(old=old,new=new,after_stale=result, actor=actor,event=event)


def route(strategy, demand):
    # Two indistinguishable destinations, one reusable permit each.
    slots = [permit(),permit()]
    prices = [0,0]
    served = [0,0]
    trace = []
    for t, active in enumerate(demand):
        asks = [[],[]]
        for i in active:
            if strategy == "fixed":
                target = i
            elif strategy == "rotate":
                target = (i+t)%2
            else:
                target = int(prices[1] < prices[0])
            asks[target].append(i)
        trace.append(asks)
        for j, ids in enumerate(asks):
            for i in ids:
                receipt = transact(slots[j],"claim",i+1)["token"]
                if receipt:
                    served[i] += 1
                    winner = i+1, receipt
            if ids:
                transact(slots[j],"finish",*winner)
            if strategy == "price":
                prices[j] += len(ids)-1
    return served, trace


def market():
    # Same actor IDs and fixed arrival order. Missed service expires each tick.
    out = {}
    for strategy in ("fixed","rotate","price"):
        totals = [0,0]
        for demand in product([(),(0,),(1,),(0,1)], repeat=4):
            service, _ = route(strategy,demand)
            totals = [a+b for a,b in zip(totals,service)]
        out[strategy] = dict(served=totals, constant=route(strategy,[(0,1)]*4))
    return out


if __name__ == "__main__":
    print(json.dumps(dict(witness=separate(), boundary=boundary(),market=market()),indent=2))
