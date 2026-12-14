"""Audit files offline without importing the experiment, compiler or stored transitions."""
import json
from itertools import product
from math import prod
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).parent
def read(name):
    return json.loads((ROOT/(name+".json")).read_text())


def errors():
    shared=[56,0,0,8]
    independent=[49,7,7,1]
    total=0
    for sequence in product(range(4),repeat=8):
        total+=min(prod(shared[i] for i in sequence),prod(independent[i] for i in sequence))
    return total/(2*64**8)


def score(copy,turn):
    # Work in units of 1/128. Conditional probability of using the same
    # disturbance is copy/2, even if the bits happen to be equal anyway.
    live=Counter({(False,False,False):1})
    cost=0
    for time in range(16):
        out=Counter()
        for (inverted,pending,different),mass in live.items():
            p=7 if inverted != (turn and time>=8) else 1
            q=8-p
            for misses,weight in enumerate([
                    copy*q*8+(2-copy)*q*q,
                    (2-copy)*2*p*q,
                    copy*p*8+(2-copy)*p*p]):
                cost+=4*misses*mass*weight*128**(15-time)
                if misses==0:
                    key=(inverted,False,different)
                elif misses==1:
                    key=(inverted,pending,True)
                else:
                    votes=int(pending)+1+int(different)
                    key=(inverted^(votes>=2),bool(votes%2),different)
                out[key]+=mass*weight
        live=out
    assert sum(live.values())==128**16
    return round(cost/128**16,8)


def main():
    reader=read("reader")
    assert errors()==reader["minimumError"]["8"]
    scores=read("votes")["scores"]
    for name,copies in (("shared",2),("sync",2),("independent",0),("mixed",1)):
        for change in (False,True):
            result=scores[name+("-turn" if change else "-same")]["agree-split"]
            assert score(copies,change)==result["loss"]
    data=read("intervention")
    for mode in ("open","reverse","raw"):
        for t in data["probe"]["result"][mode]["actual"]:
            assert (t["transcript"][0]!=t["transcript"][1])==(t["kind"] in ("linked","shared"))
    assert all(r["withTest"]>r["passive"] for r in data["costs"].values())
    assert len(data["probe"]["edges"])==36
    iso=read("isolation")
    assert iso["edges"]==84 and len(iso["trials"])==32
    for t in iso["trials"]:
        expected = "unknown" if t["fault"] in ("frozen","sham") else (
            "shared" if t["kind"]=="shared" or t["fault"]=="bypass" else "separate")
        assert t["trace"]["decision"]==expected
    print("All 65,536 eight-pair transcripts, eight expected losses and intervention checks agree.")


if __name__=="__main__":
    main()
