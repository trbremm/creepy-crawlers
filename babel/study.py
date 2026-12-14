"""Babel. Run from repository root with python -m babel.study."""
from itertools import product, permutations
from collections import Counter
from pathlib import Path
import json
from basis.language import compile_bit, run, rows

HOME = Path(__file__).parent
BITS = (0, 1)
TABLES = tuple(product(BITS, repeat=2))
SHELF = {"same": "01", "mirror": "10", "parity": "0110", "vote": "00010111"}


def gene(t):
    return ["same", "x"] if tuple(t) == BITS else (
        ["mirror", "x"] if tuple(t) == (1, 0) else t[0])


def grow(tree, ports="x"):
    program = compile_bit(tree, list(ports), SHELF)
    return tuple(run(program, rows(len(ports))))


# Cache only the complete phenotype of a memoryless compiled organ.
ORGANS = {t: grow(gene(t)) for t in TABLES}
assert all(k == v for k, v in ORGANS.items())


def act(pair, x, wire=BITS):
    s, r = pair
    return ORGANS[r][ORGANS[wire][ORGANS[s][x]]]


def score(pair, wire=BITS, task=BITS):
    return sum(act(pair, x, wire) == task[x] for x in BITS)


def proposals(seed, count=64):
    # Fixed portable schedule for the observatory. Independent of outcomes.
    for _ in range(count):
        seed = (1664525 * seed + 1013904223) % 2**32
        yield seed >> 30


def learn(pair, seed, ties=True, scramble=False, wire=BITS, task=BITS, side=None):
    history = []
    coins = proposals(seed + 5000, 130)
    reward = lambda p: next(coins) % 3 if scramble else score(p, wire, task)
    value = reward(pair)
    for i, j in enumerate(proposals(seed), 1):
        if value == 2 and not scramble:
            break
        if side is not None:
            j = 2*side + j % 2
        bits = list(sum(pair, ()))
        bits[j] ^= 1
        trial = tuple(bits[:2]), tuple(bits[2:])
        new = reward(trial)
        if new > value or (ties and new == value):
            pair, value = trial, new
            history.append([i, j, pair, value])
    return pair, history


def assess(p):
    # Fresh boards, all previous/current combinations, reverse order.
    s, r = map(lambda t: grow(gene(t)), p)
    return [int(r[s[x]] == x) for prev, x in reversed(list(rows(2)))]


def bridge(s, r):
    # A single reward on state zero. Neither table is read by the adapter.
    return BITS if act((s, r), 0) == 0 else (1, 0)


def schools():
    starts = list(product(TABLES, repeat=2))
    control = BITS, BITS
    assert all(score(control, cut) == 1 for cut in ((0, 0), (1, 1)))
    assert sum(control[1][m] == x for x, m in rows(2)) == 2
    assert sum(control[1][control[0][prev]] == x for prev, x in rows(2)) == 2
    assert score(control) == 2
    reports = {}
    for mode in ("sham", "strict", "neutral"):
        trials = []
        for p, seed in product(starts, range(1, 33)):
            q, h = learn(p, seed, mode != "strict", mode == "sham")
            trials.append([p, seed, q, score(q), h[-1][0] if h else 0])
        reports[mode] = trials
    result = reports["neutral"]
    first = next(t for t in result if score(t[0]) < 2 and t[3] == 2)
    a, history = learn(*first[:2])
    b = next(t[2] for t in result if t[3] == 2 and score(t[0]) < 2 and t[2] != a)
    for pair in (a, b):
        s, r = pair
        assert s[0] != s[1] and r[0] != r[1] and all(assess(pair))
        assert [score(pair, w) for w in (BITS, (0,0), BITS, (1,0))] == [2,1,2,0]
        assert all(len({act(pair, x, (m,m)) for x in BITS}) == 1 for m in BITS)
    drift = {}
    for label, w, task in (("wire", (1,0), BITS), ("task", BITS, (1,0))):
        new, log = learn(a, 1, wire=w, task=task, side=1)
        drift[label] = dict(events=log, new=score(new, w, task), retained=score(new))
    return reports, a, b, history, drift


def tower(a, b):
    # Both directions. Calibration at 0, independent test at 1.
    mat = []
    for (s, _), (_, r) in product((a,b), repeat=2):
        w = bridge(s,r)
        assert act((s,r),1,w) == 1
        mat.append(dict(pair=[s,r], direct=score((s,r)), bridge=gene(w),
                        corrected=score((s,r),w), twice=score((s,r),tuple(w[i] for i in w))))
    s, r = a[0], b[1]
    correction = gene(bridge(s,r))
    # Three separately compiled speakers, majority wire and a local private operand.
    def insert(t, child):
        return [t[0], child] if isinstance(t, list) else t
    speakers = [gene(s) for _ in range(3)]
    def compose(n):
        votes = [["mirror",t] if i<n else t for i,t in enumerate(speakers)]
        message = insert(correction, ["vote", *votes])
        receiver = insert(gene(r), message)
        board = grow(["parity", receiver, "y"], "xy")
        return sum(z == x^y for z,(x,y) in zip(board,rows(2)))
    # Sequential turnover from every possible naive table, keeping the other side.
    turnover = []
    for naive, newcomer in product(TABLES, repeat=2):
        q, h = learn((naive,a[1]), 11, side=0)
        final, k = learn((q[0],newcomer), 29, side=1)
        turnover.append([naive,newcomer,score((naive,a[1])),score(q),
                         score(final),len(h),len(k)])
    return dict(matrix=mat, injuries=[compose(n) for n in range(4)], turnover=turnover)


def temporal():
    # Trial selection gets total success only. Length, clock and alphabet supplied.
    def fit(words, targets):
        best, count = -1, 0
        for code in product(range(words),repeat=3):
            for read in product(range(3),repeat=words):
                count += 1
                hits = sum(read[c] == t for c,t in zip(code,targets))
                if hits > best:
                    best, saved = hits, (code,read)
        return dict(hits=best, first=saved, tried=count)
    one = fit(2,range(3))
    merged = fit(2,(0,1,0))
    two = fit(4,range(3))
    codes, reader = two["first"]
    # Compile two binary output rails, reading last tick through a delay.
    from basis.language import network
    def decode(word):
        result = 0
        for shift in (1,0):
            table = "".join(str(v >> shift & 1) for v in reader)
            prog = network({"out":["pick","~memory","x"],"memory":"x"},["x"],{"pick":table})
            result = 2*result + list(run(prog,[(x,) for x in word]))[-1]
        return result
    sent = [divmod(c,2) for c in codes]
    tests = {name:[decode(f(w)) for w in sent] for name,f in (
        ("intact",lambda w:w), ("reset",lambda w:w[1:]),
        ("repeat",lambda w:w*1 + w[1:]), ("reverse",lambda w:w[::-1]))}
    assert tests["intact"] == [0,1,2]
    return dict(one=one, merged=merged, two=two, tests=tests)


def main():
    trials,a,b,h,drift = schools()
    summary = {}
    for mode,data in trials.items():
        summary[mode] = dict(perfect=sum(t[3]==2 for t in data),
            from_imperfect=sum(t[3]==2 and score(t[0])<2 for t in data),
            copies=sum(t[2]==(BITS,BITS) for t in data),
            constants=sum(t[3]==2 and all(len(set(g))==1 for g in t[0]) for t in data))
    genome = dict(speaker=gene(a[0]), listener=gene(a[1]), language=SHELF,
                  development=dict(seed=1,start=trials["neutral"][0][0],limit=64,ties=True),
                  stranger=gene(b[0]), adapter=gene(bridge(b[0],a[1])))
    result = dict(summary=summary,first=a,other=b,history=h,drift=drift,
                  tower=tower(a,b),time=temporal())
    for name,obj in (("trials",trials),("word",genome),("results",result)):
        path = HOME/(name+".json")
        data = json.dumps(obj,indent=None if name=="trials" else 2)+"\n"
        if path.exists():
            assert path.read_text()==data, name
        else:
            path.write_bytes(data.encode())
    print(summary,a,h,drift,result["time"],result["tower"]["injuries"])

if __name__ == "__main__":
    main()
