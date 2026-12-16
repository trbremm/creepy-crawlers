"""Independent audit of feedback provenance, route selection and held-out losses."""
import gzip
import json
from random import Random
import numpy as np
from .recall_consequences import DEST, OUT, TASKS, read


def audit():
    history = read(DEST/"learning.json")
    results = read(DEST/"results.json")
    with gzip.open(DEST/"panels.jsonl.gz","rt") as f:
        panels = [json.loads(s) for s in f]
    report = {}
    for task in TASKS:
        old = np.array(read(OUT/(task+".json"))["table"])[...,:2].mean(axis=-1)
        fresh = np.array(read(DEST/(task+".json"))["table"])[...,:2].mean(axis=-1)*30
        training_changes = disagreements = nonzero = switches = informed = 0
        positive = sampled_changes = 0
        values = []
        for n,state in enumerate(history[task]):
            sums = np.zeros((6,6,2))
            counts = np.zeros_like(sums)
            for e in state["final"]["events"]:
                a,b = e["key"]
                disagreements += 1
                seed = 1200000+n*10000+e["step"]
                rng = Random(seed+4000000)
                assert [rng.randrange(4),rng.randrange(4,16)] == [e["design"],e["later"]]
                weights = np.exp(8*sums[a,b]/(2+counts[a,b]))
                assert abs(weights[0]/weights.sum()-e["p"]) < 1e-12
                u = rng.random()
                assert int(u>=e["p"])==e["route"]
                sampled_changes += int(int(u>=.5)!=e["route"])
                training_changes += int(e["p"]!=.5)
                before,after,trial = map(tuple,(e["before"],e["after"],e["trial"]))
                assert after == min((before,trial),key=lambda p: old[e["design"]][p])
                future = old[e["later"]]
                reward = np.tanh(4*(future[before]-future[after])/future[before])
                assert abs(reward-e["delayed"]) < 1e-12
                nonzero += int(reward!=0)
                positive += int(reward>0)
                sums[a,b,e["route"]] += reward
                counts[a,b,e["route"]] += 1
            np.testing.assert_allclose(sums,state["final"]["pair"][0],atol=1e-12)
            np.testing.assert_array_equal(counts,state["final"]["pair"][1])
            values.append(sums/(counts+2))
        losses = []
        ids = set()
        for p in panels:
            if p["task"]!=task:
                continue
            assert p["seed"] not in ids
            ids.add(p["seed"])
            key = tuple(p["key"])
            v = values[p["line"]][key]
            np.testing.assert_allclose(v,p["values"],atol=1e-12)
            assert int(v[1]>v[0])==p["route"]
            if p["options"][0]!=p["options"][1]:
                switches += p["route"]
                informed += int(v[0]!=v[1])
            y = []
            for opt,win in zip(p["options"],p["winners"]):
                path = list(map(tuple,p["first_five"]+[opt]))
                assert len(set(path))==6
                assert tuple(win)==min(path,key=lambda z:fresh[p["design"]][z])
                y.append(fresh[4:,win[0],win[1]])
            np.testing.assert_allclose(np.mean(y,axis=1),p["loss"],atol=1e-12)
            losses.append([*y,y[p["route"]]])
        assert len(ids)==1024
        for arm,loss in zip(("follow","repeat","learned"),np.mean(losses,axis=0)):
            np.testing.assert_allclose(loss,results[task]["arms"][arm]["exam"],atol=1e-10,rtol=0)
        report[task] = dict(training_disagreements=disagreements,nonzero=nonzero,
            positive=positive,probability_changed=training_changes,
            changed_training_draw=sampled_changes,test_unequal_values=informed,
            test_switched_route=switches)
    print(report)
    (DEST/"audit.json").write_text(json.dumps(report,indent=2))


if __name__=="__main__":
    audit()
