"""Separate follow-up. Neither participant sees joint scores or the other's table."""
from random import Random
from itertools import product
from collections import Counter
import json
from .study import HOME, ORGANS, TABLES, BITS, score, assess


class Organ:
    def __init__(self, table, seed):
        self.table = table
        self.coin = Random(seed)

    def send(self, index):
        self.index = index
        return ORGANS[self.table][index]

    def feedback(self, won, compulsory):
        flip = self.coin.randrange(2)
        if not won and (compulsory or flip):
            t = list(self.table)
            t[self.index] ^= 1
            self.table = tuple(t)


def encounter(pair, seed, mode):
    order, sham = Random(seed), Random(seed+3000)
    scout = Organ(pair[0],seed+1000)
    keeper = Organ(pair[1],seed+2000)
    trace = []
    for _ in range(32):
        for x in order.sample(BITS,2):
            m = scout.send(x)
            door = keeper.send(m)
            won = bool(sham.randrange(2)) if mode == "sham" else door == x
            for organ in (scout,keeper):
                organ.feedback(won,mode=="both")
            trace.append([x,m,door,won,scout.table,keeper.table])
    return (scout.table,keeper.table),trace


def main():
    report = {}
    for mode in ("sham","both","local"):
        counts = Counter()
        for start in product(TABLES,repeat=2):
            for seed in range(1,33):
                final, trace = encounter(start,seed,mode)
                counts["hits"] += score(final)
                if score(final)==2:
                    counts["perfect"] += 1
                    counts["from_imperfect"] += int(score(start)<2)
                    counts["constants"] += int(all(len(set(t))==1 for t in start))
                    counts["copies"] += int(final[0]==BITS)
                    assert all(assess(final))
        report[mode] = dict(counts)
    print(report)
    # Export environmental draws only. The lab computes messages and edits live.
    order, a, b = Random(1), Random(1001), Random(2001)
    draws = [[x,a.randrange(2),b.randrange(2)]
             for _ in range(32) for x in order.sample(BITS,2)]
    js = HOME.parent/"docs/babel/draws.js"
    content = "const draws = "+json.dumps(draws)+";\n"
    if js.exists():
        assert js.read_text()==content
    else:
        js.write_bytes(content.encode())
    report["witnesses"] = {m:encounter(((0,0),(0,0)),1,m)[1] for m in report}
    data = json.dumps(report)+"\n"
    path = HOME/"local.json"
    if path.exists():
        assert path.read_text()==data
    else:
        path.write_bytes(data.encode())


if __name__=="__main__":
    main()
