"""python -m cambrian.replay   |   python -m cambrian.replay play"""
import json
import sys
from itertools import product
from collections import Counter
from agent_shelf.information.breadth import FAMILY, WORLDS, bit
from .boards import BASE, FULL, grammar, permit, poll, read, sentences, transact
from .inquiry import diagnose

BLIND = "A B union C union total sign"
NAIVE = "A total B total add C total add sign"
LOCAL = "A total sign B total sign add C total sign add sign"
RIVALS = dict(keyed=BLIND, plain=NAIVE, local=LOCAL)


def sign(x):
    return int(x > 0) - int(x < 0)


def cases(width):
    # Independent generator. Each key absent or one sign in any nonempty subset.
    columns = [(0, 0, 0)] + [tuple(v*x for x in mask)
                              for v in (-1, 1) for mask in list(product(range(2), repeat=3))[1:]]
    for cols in product(columns, repeat=width):
        yield tuple(zip(*cols)), sign(sum(next((v for v in col if v), 0) for col in cols))


def search(ops):
    data = list(cases(2))
    hits, behaviors = [], set()
    for size in range(1, 10):
        for words in sentences(3, size, ops):
            board = poll(words, 2, ops)
            results = tuple(read(board, *rows) for rows, _ in data)
            behaviors.add(results)
            if results == tuple(y for _, y in data):
                hits.append(words)
    # Count unconstrained strings with exactly three leaves in order.
    from math import comb
    raw = sum(comb(n, 3)*len(ops)**(n-3) for n in range(3, 10))
    return dict(raw=raw, legal=sum(len(list(sentences(3,n,ops))) for n in range(1,10)),
                distinct=len(behaviors), exact=hits)


def elections(width):
    boards = {k: poll(v, width) for k, v in RIVALS.items()}
    bins = Counter()
    errors = Counter()
    for rows, truth in cases(width):
        kind = "overlap" if any(sum(map(abs,c)) > 1 for c in zip(*rows)) else "disjoint"
        bins[kind] += 1
        for k, b in boards.items():
            errors[k+"_"+kind] += read(b, *rows) != truth
    assert errors["keyed_overlap"] == errors["keyed_disjoint"] == errors["plain_disjoint"] == 0
    return dict(cases=dict(bins), errors=dict(errors),
                compiled_steps={k:len(b.program["steps"]) for k,b in boards.items()})


def leases(consume):
    # Independent oracle is a ledger of outstanding claims and stock.
    actions = [("claim",1,0), ("claim",2,0), ("refill",1,0)] + list(
        product(("cancel","finish"), (1,2), (1,2)))
    b = permit(consume)
    checks = 0
    for path in product(actions, repeat=3):
        b.reset()
        stock, issued, ledger = 1, 0, {}
        for op, who, ticket in path:
            token = 0
            if op == "claim" and stock > len(ledger):
                issued += 1
                token = issued
                ledger[issued] = who
            if op in ("cancel","finish") and ledger.get(ticket) == who:
                del ledger[ticket]
                stock -= int(consume and op == "finish")
            if op == "refill":
                stock = 1
            owner = next(iter(ledger.values()), stock-1)
            assert transact(b,op,who,ticket) == dict(owner=owner, token=token)
            checks += 1
    return dict(paths=len(actions)**3, ticks=checks, steps=len(b.program["steps"]))


def stale():
    traces = {}
    for check in (False, True):
        for last in (1, 2):
            b = permit(receipts=check)
            path = [("claim",1,0), ("cancel",1,1), ("claim",1,0),
                    ("cancel",1,last), ("claim",2,0)]
            owners = [transact(b,*step)["owner"] for step in path]
            assert owners[-1] == (1 if check and last == 1 else 2)
            traces[f"checked={check} cancel={last}"] = owners
    for shared in (True, False):
        a = permit()
        b = a if shared else permit()
        grants = [transact(x,"claim",i)["token"] for i,x in enumerate((a,b),1)]
        assert sum(bool(t) for t in grants) == 2-int(shared)
        traces[f"shared={shared} tokens"] = grants
    return traces


def workflow():
    examples = dict(smoke=("10000","00000","00000"), overlap=("1-000","1-000","10-00"),
                    split=("10000","01000","00---"), repeat=("10000","10000","1--00"))
    rows = {k:[[{"1":1,"-":-1,"0":0}[x] for x in s] for s in v] for k,v in examples.items()}
    # Predict from specifications before calling the compiler.
    tests = {}
    for k,r in rows.items():
        union = {i:x for row in r for i,x in enumerate(row) if x}
        tests[k] = dict(keyed=sign(sum(union.values())), plain=sign(sum(map(sum,r))),
                        local=sign(sum(sign(sum(row)) for row in r)))
    runs = {}
    for name, order in dict(smoke=list(rows), coordinator=["overlap","split","repeat","smoke"],
                            guided=None).items():
        runs[name] = {}
        for model, words in RIVALS.items():
            b = poll(words,5)
            t = diagnose(RIVALS, tests, lambda k:read(b,*rows[k]),order)
            assert t[-1][-1] == (model,)
            runs[name][model] = t
    return dict(predictions=tests, traces=runs)


def teacher():
    # Transfer to the existing L/M/B hive tasks. Unknown student = one of four rules.
    tests = {format(i,"03b"):{k:bit(v,i) for k,v in FAMILY.items()} for i in WORLDS}
    return {mode:{k:[x[0] for x in diagnose(FAMILY, tests,
            lambda s:bit(v,int(s,2)),order)] for k,v in FAMILY.items()}
            for mode,order in [("numeric",list(tests)),("guided",None)]}


def play():
    print(*grammar(FULL),sep="\n")
    words = BLIND
    print("Enter three rows like +-0 +0- +00, or = followed by a program. Empty exits.")
    while True:
        try:
            line = input(words+"> ").strip()
            if not line:
                break
            if line.startswith("="):
                if poll(line[1:].strip(),3).shape[0] != 3:
                    raise ValueError("use A, B and C")
                words = line[1:].strip()
                continue
            rows = [[{"+":1,"-":-1,"0":0}[x] for x in r] for r in line.split()]
            print(read(poll(words,len(rows[0])),*rows))
        except (ValueError, KeyError) as err:
            print("Check rows or program", err)
        except EOFError:
            break


def main():
    if "play" in sys.argv:
        return play()
    print(json.dumps(dict(bench=leases(False), crate=leases(True), stale=stale(),
                          workflow=workflow(), teacher=teacher(), base=search(BASE),
                          expanded=search(FULL), elections=elections(3)), indent=2))


if __name__ == "__main__":
    main()
