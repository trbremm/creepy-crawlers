"""Two learned decisions in separate Voice contact addresses."""
import json
import random
import sys
from statistics import mean,pstdev
from .wing_territory import lessons,measure,SEEDS,play,save,ROOT,offline

RAW="raw" in sys.argv
REV=13 if RAW else 14
HOME=ROOT/"escher/ink"/("pressure" if RAW else "calibrated")


def teach(seed,examples):
    jobs=[]
    units={k:[f([e[k] for e in examples]) for f in (mean,pstdev)] for k in ("pressure","area","span")}
    def scale(e,k,old):
        return old if RAW else (e[k]-units[k][0])/units[k][1]
    for key in ("area","span","birth"):
        rng=random.Random(seed)
        items=[]
        groups=[[],[]]
        for e in examples:
            before,local,up=e["counts"]
            good=max(local,up)>before
            x=e["span"]/16 if key=="span" else e["area"]/256
            x=scale(e,"span" if key=="span" else "area",x)
            items.append(dict(input=[scale(e,"pressure",(4095-e["pressure"])/512),1],
                              output=[1 if good else -1,0],widths=[1,1]))
            if good:
                groups[up>local].append(dict(input=[x,1],output=[1 if up>local else -1,0],widths=[1,2]))
        assert all(groups)
        deck=[]
        for _ in range(60):
            deck+=rng.sample(items,len(items))
            pairs=[g[i%len(g)] for g in groups for i in range(max(map(len,groups)))]
            deck+=rng.sample(pairs,len(pairs))
        jobs.append(dict(lessons=deck,cut=dict(freeze=key=="birth")))
    frozen=dict(zip(("area","span","birth"),offline(seed,jobs,routing=True),strict=True))
    if not RAW:
        for brain in frozen.values():
            brain["units"]=units
    return frozen


def test(seed,shape,brains):
    jobs={k:dict(router=brains[k]) for k in brains}
    for key in ("motor","split"):
        jobs[key]=dict(router=brains["area"])
    trials=play(seed,shape,list(jobs),REV,jobs)
    schedule=measure(trials["area"])["routes"]
    controls=dict(misdirect=dict(schedule=schedule),
                  sameTime=dict(schedule=["rest" if s=="rest" else "local" for s in schedule]),
                  allUp=dict(schedule=["rest" if s=="rest" else "up" for s in schedule]))
    trials.update(play(seed,shape,list(controls),REV,controls))
    metrics={k:measure(v) for k,v in trials.items()}
    for key in controls:
        assert [x=="rest" for x in metrics[key]["routes"]]==[x=="rest" for x in schedule]
    for key in ("motor","split"):
        assert metrics[key]["rest"]==24
        assert trials[key]["snap"][3]["ink"]==trials[key]["snap"][-1]["ink"]
    assert trials["area"]==play(seed,shape,["area"],REV,jobs)["area"]
    if shape=="Reed":
        flat=json.loads((HOME.parent/"rest/scores.json").read_bytes())[shape][str(seed)]["flat"]
        metrics["flat"]=dict(cells=flat["frames"][-1]["cells"][1],offsets=flat["offsets"],
                             missing=flat["frames"][-1]["missing"],rest=flat["rests"],up=24)
    save(HOME/f"{shape}-{seed}.json",trials)
    print(shape,seed,{k:(v["cells"],v["up"],v["rest"],v["missing"]) for k,v in metrics.items()},flush=True)
    return metrics


if __name__=="__main__":
    HOME.mkdir(exist_ok=True,parents=True)
    for seed in SEEDS:
        examples=lessons(seed,REV)
        brains=teach(seed,examples)
        save(HOME/f"{seed}.json",dict(examples=examples,brains=brains))
        print("frozen",seed,flush=True)
    results={}
    for shape in (("Reed",) if RAW else ("Reed","Reed-T")):
        results[shape]={}
        for seed in (SEEDS[:1] if RAW else SEEDS):
            brains=json.loads((HOME/f"{seed}.json").read_bytes())["brains"]
            results[shape][seed]=test(seed,shape,brains)
            save(HOME/"scores.json",results)
