"""Run python -m agent_shelf.information.growth from the project root."""
from collections import Counter
import json
from pathlib import Path
from statistics import mean, pvariance
from random import Random

from volumes.artifacts import field_runner, read
from volumes.field_board import compile_board
from .breadth import CUTS, EDITS, PAIRS, WORLDS, requirement, up

BOARD = Path(__file__).resolve().parents[2]/"volumes/boards/relay.json"
LAYOUTS = ((1,2,3),(1,3,4),(1,2,4))
TAPS = ("@signal","head.out","direct.out","delayed.out")
BASE = ("first","second","extra_tick")
NEEDS = {f:requirement(f,EDITS["once"]) for f in CUTS}
TIMES = (3,4,5)


def build(lags, taps=()):
    spec = read(BOARD)
    module = spec["modules"]["wire"]
    for node, lag in zip(("direct","delayed"),lags[1:]):
        module["nodes"][node]["inputs"] = [
            "head.out" if lag == 2 else {"from":"head.out","delay":lag-2}]
    for i in taps:
        name = f"bud{i}"
        module["nodes"][name] = dict(op="shelf_relay",inputs=[TAPS[i]])
        module["outputs"][name] = dict(type="dip64",source=name+".out")
    return field_runner(compile_board(spec))


def pulses(seed, n, condition="fresh"):
    rng = Random(seed)
    lo, hi = (.15,.45) if condition=="weak" else (.45,.85)
    for x in WORLDS:
        for _ in range(n):
            values = [rng.uniform(lo,hi)*(1 if x&mask else -1) for mask in (4,2,1)]
            if condition=="erase":
                values[1] = 0
            yield x, values+[0.]*3


def replay(runner, cases):
    for x, values in cases:
        runner.reset()
        out = [runner.step({"signal":v}) for v in values]
        for t in TIMES:
            base = tuple(out[t][k] for k in BASE)
            prior = (values[t-1],)+tuple(out[t-1][k] for k in BASE)
            yield t,x,base,prior,out[t]


def collect(runner, cases):
    data = {t:{key:[] for key in ["base",*range(4),*TAPS]} for t in TIMES}
    for t,x,base,prior,out in replay(runner,cases):
        data[t]["base"].append((x,base))
        for i,k in enumerate(TAPS):
            data[t][i].append((x,base+(out[f"bud{i}"],)))
            data[t][k].append((x,base+(prior[i],)))
    return data


def quantized(rows):
    return [(x,tuple(int(v>.10)-int(v<-.10) for v in vs)) for x,vs in rows]


def separated(rows):
    codes = [set() for _ in WORLDS]
    for x,code in quantized(rows):
        codes[x].add(code)
    return sum(1<<j for j,(a,b) in enumerate(PAIRS) if codes[a].isdisjoint(codes[b]))


def select(train, options):
    before = separated(train["base"])
    gains = [(separated(train[i]) & ~before).bit_count() for i in options]
    return options[gains.index(max(gains))] if max(gains) else "base"


def score(train, test):
    # Nearest calibration codes vote, including duplicate observations.
    known = quantized(train)
    def predict(q):
        distances = [sum(abs(a-b) for a,b in zip(q,c)) for _,c in known]
        nearest = min(distances)
        return Counter(x for (x,_),d in zip(known,distances) if d==nearest).most_common(1)[0][0]
    guesses = {}
    hits = 0
    for x,q in quantized(test):
        if q not in guesses:
            guesses[q] = predict(q)
        hits += guesses[q]==x
    mask = separated(test)
    return (hits/len(test),mask.bit_count(),len(up(mask,NEEDS)))


def decide(lags,t,train):
    chosen = select(train,range(4))
    schedule = next((i for i,lag in enumerate((0,)+lags)
                     if lag+1 in range(t-2,t+1) and lag+1 not in lags),"base")
    variance = max(range(4),key=lambda i:pvariance(v[-1] for _,v in train[i]))
    wire = "base" if chosen=="base" else TAPS[chosen]
    best_wire = select(train,TAPS)
    # A conservative builder buys a new relay only for a strict calibration gain.
    buy = chosen if separated(train[chosen]).bit_count() > separated(train[best_wire]).bit_count() else best_wire
    return dict(refit="base",target=chosen,variance=variance,schedule=schedule,
                wire=wire,wire_search=best_wire,builder=buy)


def evaluate(train,test,t,actions):
    rows = {k:score(train[t][i],test[t][i]) for k,i in actions.items()}
    rows["stale"] = score(train[3]["base"],test[t]["base"])
    rows["random"] = averages([score(train[t][i],test[t][i]) for i in range(4)])
    return rows


def averages(rows):
    return [mean(col) for col in zip(*rows)]


def study():
    records = []
    for lags in LAYOUTS:
        scout = build(lags,range(4))
        train = collect(scout,pulses(34,4))
        policies = {t:decide(lags,t,train[t]) for t in TIMES}
        # Compile just the selected relay, then check equivalence to the
        # parallel counterfactual board on every fresh calibration-range probe.
        for i in {a["target"] for a in policies.values()}:
            single = build(lags,() if i=="base" else (i,))
            for left,right in zip(replay(single,pulses(35,8)),replay(scout,pulses(35,8)),strict=True):
                assert left[:4]==right[:4]
                assert all(right[4][k]==v for k,v in left[4].items())
        for condition in ("fresh","weak","erase"):
            for seed in (35,36,37):
                test = collect(scout,pulses(seed,8,condition))
                for t in TIMES:
                    records.append(dict(lags=lags,t=t,condition=condition,seed=seed,
                                        actions=policies[t],scores=evaluate(train,test,t,policies[t])))
    return records


def summary(records):
    return {cond:{k:averages([r["scores"][k] for r in records if r["condition"]==cond])
                  for k in records[0]["scores"]} for cond in ("fresh","weak","erase")}


if __name__=="__main__":
    rows = study()
    print(json.dumps(dict(metrics=["accuracy","pairs","cuts"],means=summary(rows),runs=rows)))
