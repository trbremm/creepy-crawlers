"""Outcome relevance of the same relay replies, with and without a count constraint."""
from collections import Counter
import json
from pathlib import Path
import random

from .branch_school import train, PATHS, QUESTIONS
from .branch_relay import pair
from .branch_valves import links
from mendel.branch_field import grow_relay, relay
from volumes.branch_field import neighbour

OUT = Path(__file__).resolve().parents[1]/"pandora/results/valves/valve_rivers.json"


def groups(row, q, seed):
    for half in range(2):
        labels = [q[i] for i in range(4) for _ in range(64)]
        shuffled = labels.copy()
        random.Random(seed*2+half).shuffle(shuffled)
        counts = Counter()
        for j,y in enumerate(labels):
            i = j//64
            key = row["order"][512+128*i+64*half+j%64]
            counts[i,key,y,shuffled[j]] += 1
        yield counts


def observe(net, row, groups_for_q, q):
    net.field.settle(q,cut=True)
    records = []
    cache = {}
    for batch in groups_for_q:
        events = []
        for (i,key,y,shuffle),n in batch.items():
            if (i,key) not in cache:
                path = [tuple(row["ports"][i])]
                for k in row["walks"][key]:
                    path.append(neighbour(path[-1],int(k)))
                first,second = pair(net,path,2)
                net.tick(())
                total = first+second
                vote = (sum(total)>0)-(sum(total)<0)
                cache[i,key] = (vote, vote if len(total)==2 else 0,
                                int(first==second==[y]),len(total))
            events.append((*cache[i,key],y,shuffle,n))
        records.append(events)
    return records


def measure(records):
    fit,test = records
    c = Counter()
    for name,b in (("pool",0),("two",1)):
        for mode,y in (("aligned",4),("shuffled",5),("identical",None)):
            value = lambda r: 1 if y is None else r[y]
            # One conditional mean per output sign. Global training mean for unseen states.
            def mean(rows):
                return sum(value(r)*r[-1] for r in rows)/sum(r[-1] for r in rows)
            means = {k:mean([r for r in fit if r[b]==k]) for k in {r[b] for r in fit}}
            baseline = mean(fit)
            c[name+"_"+mode] = sum(r[-1]*(value(r)-means.get(r[b],baseline))**2 for r in test)
        c[name+"_correct"] = sum(r[-1] for r in test if r[b]==r[4])
    for part in records:
        c["both"] += sum(r[-1]*r[2] for r in part)
    c["events"] = sum(r[-1]*r[3] for r in test)
    c["n"] = sum(r[-1] for r in test)
    return c


def assay(row):
    nets = {k:grow_relay(relay(k),row["ports"]) for k in ("forward","valve","flip","open")}
    for net in nets.values():
        train(row,net.field)
    assert links(nets["flip"]) == {(b,a) for a,b in links(nets["valve"])}
    result = {k:Counter() for k in nets}
    for j,q in enumerate(QUESTIONS.values()):
        batch = list(groups(row,q,100*row["seed"]+j))
        for k,net in nets.items():
            result[k].update(measure(observe(net,row,batch,q)))
    return dict(seed=row["seed"],arms=result)


def report(rows):
    assert [r["seed"] for r in rows] == list(range(237,261))
    for k in rows[0]["arms"]:
        total = Counter()
        for r in rows:
            total.update(r["arms"][k])
        print(k,{key:round(value/total["n"],6) if "_" in key and "correct" not in key else value
                 for key,value in total.items()})
        assert total["both"]==dict(forward=36113,valve=36113,flip=645,open=36316)[k]
        assert total["n"]==18432 and not total["two_identical"] and not total["pool_identical"]


if __name__=="__main__":
    rows = [assay(r) for r in json.loads(PATHS.read_bytes()) if 237<=r["seed"]<=260]
    report(rows)
    OUT.write_text(json.dumps(rows,indent=2,allow_nan=False)+"\n",encoding="utf8")
