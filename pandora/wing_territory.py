"""Train only on Comet outcomes and test three routes on Reed."""
import json
import random
from .ink_duet import ROOT,SEEDS,play,save,unpack,spaces
from .artist_pair import offline

HOME=ROOT/"escher/ink/territory"


def lessons(seed,revision=12):
    row=play(seed,"Comet",["school"],revision)["school"]
    examples=[]
    for q in row["log"][24:]:
        counts=[spaces(unpack(data,row["w"],row["h"]),3) for data in q["examples"]]
        examples.append(dict(**q["signals"],counts=counts))
    return examples


def teach(seed,examples):
    jobs=[]
    for key in ("area","span","birth"):
        rng=random.Random(seed)
        items=[]
        for _ in range(12):
            for e in rng.sample(examples,len(examples)):
                before,local,up=e["counts"]
                # Rewards arrive only in the school. Charge a quarter of
                # a cell for commissioning eight whole-wing proofs.
                x=e["span"]/16 if key=="span" else e["area"]/256
                reward=[max(-1,min(1,v/8)) for v in (local-before,up-before-.25)]
                items.append(dict(input=[x,1],output=reward,widths=[1,1]))
        jobs.append(dict(lessons=items,cut=dict(freeze=key=="birth")))
    return dict(zip(("area","span","birth"),offline(seed,jobs),strict=True))


def measure(v):
    mask=unpack(v["snap"][-1]["ink"],v["w"],v["h"])
    pins=unpack(v["pins"],v["w"],v["h"])
    assert mask.sum()==6984
    routes=[q["route"] for q in v["log"][24:]]
    return dict(routes=routes,up=routes.count("up"),rest=routes.count("rest"),
                missing=int((pins*(1-mask)).sum()),cells=spaces(mask,3),
                offsets=[spaces(mask[y:,x:],3) for y in range(3) for x in range(3)])


def test(seed,brains):
    jobs={k:dict(router=brains[k]) for k in brains}
    jobs["motor"]=dict(router=brains["area"])
    trials=play(seed,"Reed",list(jobs),12,jobs)
    schedule=measure(trials["area"])["routes"]
    controls=dict(misdirect=dict(schedule=schedule),
                  sameTime=dict(schedule=["rest" if s=="rest" else "local" for s in schedule]))
    trials.update(play(seed,"Reed",list(controls),12,controls))
    metrics={k:measure(v) for k,v in trials.items()}
    for key in controls:
        assert [x=="rest" for x in metrics[key]["routes"]]==[x=="rest" for x in schedule]
    assert metrics["motor"]["rest"]==24
    assert trials["area"]==play(seed,"Reed",["area"],12,jobs)["area"]
    baseline=json.loads((HOME.parent/"rest/scores.json").read_bytes())["Reed"][str(seed)]["flat"]
    metrics["flat"]=dict(cells=baseline["frames"][-1]["cells"][1],offsets=baseline["offsets"],
                         missing=baseline["frames"][-1]["missing"],rest=baseline["rests"],up=24)
    if seed==11:
        save(HOME/"plates.json",trials)
    print(seed,{k:(v["cells"],v["up"],v["rest"],v["missing"]) for k,v in metrics.items()},flush=True)
    return metrics


if __name__=="__main__":
    HOME.mkdir(exist_ok=True,parents=True)
    for seed in SEEDS:
        examples=lessons(seed)
        brains=teach(seed,examples)
        save(HOME/f"{seed}.json",dict(examples=examples,brains=brains))
        print("frozen",seed,flush=True)
    results={}
    for seed in SEEDS:
        brains=json.loads((HOME/f"{seed}.json").read_bytes())["brains"]
        results[seed]=test(seed,brains)
        save(HOME/"scores.json",results)
