"""Matched indexed demonstrations with correct and opposite selections."""
from itertools import product
from statistics import mean
import json
import sys
from crossover import index, bit
from single import HOME, CUBE, infer

PAIRS = ("01","10")


def question(t,h,first):
    tape = f">>> L = {t[0]}\n>>> R = {t[1]}\n"
    head = f">>> H = {h}\n"
    return (head+tape if first else tape+head) + ">>> print([L, R][H])\n"


def conditions(fresh=False):
    for first in (False,True):
        yield ("empty",first), ""
        for t,order,wrong in product(PAIRS,PAIRS,(False,True)):
            demos = "".join(question(t,t.index(y)^wrong,first)+y+"\n" for y in order)
            yield (t,order,wrong,first), demos
            if fresh and not wrong:
                neutral = "".join(question(y*2,t.index(y),first)+y+"\n" for y in order)
                yield (t,order,"neutral",first), neutral
        yield ("reset",first), ""


def probes(fresh=False):
    for key,prefix in conditions(fresh):
        for x in CUBE:
            p = prefix+question(x,x[2],key[-1])
            yield (key,x), p.translate(str.maketrans("LRH","PQI")) if fresh else p


def score(folder,fresh=False):
    data = index(probes(fresh),json.loads((folder/"raw.json").read_text())["records"])
    rows = []
    for key,_ in conditions(fresh):
        rs = [data[key,x] for x in CUBE]
        logits = [r["logit"] for r in rs]
        diffs = [logits[3]-logits[2],logits[4]-logits[5]]
        rows.append(dict(key=key,forced="".join(str(bit(r)) for r in rs),
            hits=sum(bit(r)==x[x[2]] for x,r in zip(CUBE,rs)),
            free=sum(r["top"] in ("0","1") for r in rs),
            free_hits=sum(r["top"]==str(x[x[2]]) for x,r in zip(CUBE,rs)),
            mass=mean(r["p0"]+r["p1"] for r in rs),diffs=diffs,contrast=mean(diffs),
            reset_delta=max(abs(r["logit"]-data[("empty",key[-1]),x]["logit"])
                            for x,r in zip(CUBE,rs)) if key[0]=="reset" else None))
    return rows


if __name__=="__main__":
    folder = HOME/sys.argv[1]
    fresh = "--fresh" in sys.argv
    if "--collect" in sys.argv:
        infer([p for _,p in probes(fresh)],folder)
    print(json.dumps(score(folder,fresh),indent=2))
