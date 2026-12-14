"""Run python -m babel.question. Prices in sixteenths of a missed door."""
from collections import Counter, defaultdict
from itertools import product
import json
from .study import HOME, BITS, TABLES, ORGANS

REPEAT, STOP, ASK = 0, None, 1
OPTIONS = (REPEAT, STOP, ASK)


def observe(table, probe, hidden):
    send = ORGANS[table]
    return probe, send[0], None if probe is None else send[probe], send[hidden]


def school(population, worlds):
    # Practice each question and each door on separate reset encounters.
    rewards = defaultdict(Counter)
    examples = defaultdict(set)
    for probe, door, table, x in product(OPTIONS, BITS, population, worlds):
        key = observe(table, probe, x)
        rewards[key][door] += int(door == x)
        if probe == ASK:
            examples[key[1]].add(key[2])
    doors = {k: max(BITS, key=v.get) for k,v in rewards.items()}
    gains = {}
    for first in BITS:
        best = {p: sum(max(v.values()) for k,v in rewards.items()
                       if k[:2] == (p,first)) for p in OPTIONS}
        assert best[REPEAT] == best[STOP]
        n = sum(sum(v.values()) for k,v in rewards.items() if k[:2]==(STOP,first))
        gains[first] = (best[ASK]-best[STOP], n)
    return doors, gains, examples


def replay(population, worlds):
    doors, gains, replies = school(population, worlds)
    cases = list(product(population, worlds))[::-1]

    def trial(choose):
        misses = buys = 0
        for t,x in cases:
            p = choose(ORGANS[t][0])
            buys += p is not None
            misses += doors[observe(t,p,x)] != x
        return [misses, buys]

    repeat, stop, ask = [trial(lambda first: p) for p in OPTIONS]
    assert repeat[0] == stop[0]
    curve = {}
    for fee in (1,2,3):
        def choose(first):
            saved, total = gains[first]
            return ASK if saved*16 > fee*total else STOP
        misses, buys = trial(choose)
        loss = misses*16+buys*fee
        assert loss <= min(m*16+b*fee for m,b in (repeat,stop,ask))
        curve[fee] = [misses,buys,loss]
    return dict(n=len(cases), repeat=repeat, stop=stop, ask=ask,
                possible={k:sorted(v) for k,v in replies.items()}, gains=gains,
                prices=curve)


def main():
    mirror, constant = (1,0),(1,1)
    for p in (REPEAT,ASK):
        pair = [observe(t,p,0)[1:3] for t in (mirror,constant)]
        assert (pair[0]==pair[1]) == (p==REPEAT)
    out = {name:replay(pop,worlds) for name,pop,worlds in (
        ("bijections", (BITS, mirror), (0,1,1,1)),
        ("balanced", TABLES, (0,0,1,1)),
        ("skew", TABLES, (0,1,1,1)))}
    data = json.dumps(out,indent=2)+"\n"
    path = HOME/"question.json"
    if path.exists():
        assert path.read_text()==data
    else:
        path.write_bytes(data.encode())
    for name,row in out.items():
        print(name,row)


if __name__=="__main__":
    main()
