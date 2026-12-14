"""Run python -m cambrian.generation2. The consumer exists only in this harness."""
from collections import Counter
from dataclasses import asdict
from itertools import combinations
import json
import sys
from .audit2 import audit
from .discover import learn, tick, words, LETTERS


def partitions():
    for code in words(4):
        if "".join(dict.fromkeys(code)) == LETTERS[:len(set(code))]:
            yield code


def consumer(code, quorum):
    if code == "deliveries":
        return lambda w:int(len(w)>=quorum)
    mapping = dict(zip(LETTERS,code))
    return lambda w:int(len(set(map(mapping.get,w)))>=quorum)


def verify(memory):
    board = memory.compile()
    for i, example in enumerate(memory.examples):
        for j,c in enumerate(LETTERS):
            board.reset()
            for letter in example+c:
                got = tick(board,letter)
            dest = memory.transitions[i][j]
            assert got == dict(state=dest,answer=memory.answers[dest])
    return len(board.program["steps"])


def trial(code,quorum=2,depth=1):
    oracle = consumer(code,quorum)
    m,cuts,data = learn(oracle,depth)
    steps = verify(m)
    # Fit the best next bit per (current terminal answer, letter) on observed edges.
    counts = Counter((data[w[:-1]],w[-1],y) for w,y in data.items() if w and w[:-1] in data)
    now = {(i,c):int(counts[i,c,1]>counts[i,c,0]) for i in (0,1) for c in LETTERS}

    def current(w):
        s = data[""]
        for c in w:
            s = now[s,c]
        return s

    assert max(map(len,data)) < 7
    readers = dict(discovered=m,current=current,pair=lambda w:data[w[-2:]])
    errors = Counter()
    first = None
    for w in words(7):
        y = oracle(w)
        for k,r in readers.items():
            errors[k] += int(r(w)!=y)
        if first is None and m(w)!=y:
            first = w
    # Lower bound by distinguishing every pair with an independent short suffix.
    tests = [w for n in range(4) for w in words(n)]
    witnesses = [next((t for t in tests if oracle(a+t)!=oracle(b+t)),None)
                 for a,b in combinations(m.examples,2)]
    assert None not in witnesses
    checks = audit(code,quorum,m,now,data)
    for k,item in checks.items():
        assert sum(item["length7"].get(x,0) for x in ("fp","fn")) == errors[k]
    return dict(audit=checks,code=code,quorum=quorum,depth=depth,states=len(m.answers),probes=len(data),
                longest=max(map(len,data)),steps=steps,cuts=cuts,errors=dict(errors),
                first_error=first,singletons=[m.state(c) for c in LETTERS],
                distinguishable_pairs=len(witnesses),memory=asdict(m))


def main():
    if len(sys.argv)>1:
        code = sys.argv[1]
        if code not in [*partitions(),"deliveries"]:
            raise ValueError("use a canonical mapping such as AABC, ABAC or ABCD")
        m,cuts,_ = learn(consumer(code,int(sys.argv[2])),int(sys.argv[3]))
        print("cuts (prefix, prefix, continuation, replies)",cuts)
        b = m.compile()
        for word in sys.argv[4:]:
            b.reset()
            print(word, [tick(b,c) for c in word])
        return
    results = [trial(k) for k in (*partitions(),"deliveries")]
    results.extend(trial("ABCD",3,d) for d in (1,2))
    print(json.dumps(results,indent=2))


if __name__ == "__main__":
    main()
