"""Hive guilds. All exam lookups are outside proposal and choice."""
from pathlib import Path
from random import Random
import json
import numpy as np
from mendel import guilds as dna, designer as old

HOME=Path(__file__).resolve().parents[1]/"frankenbolt-horizon"
ROLES=("explorer","judge")
ARMS=("independent","together","shuffled")
GOAL="Do it"


def read(path):
    return json.loads(path.read_bytes())


def options(path,design,exam):
    assert len(set(path))==len(path)==6 and path[0]==(0,0)
    return [design[p].tolist() for p in path],[float(exam[p]) for p in path]


def pair_loss(g,batch):
    feedback,loss=batch
    return loss[dna.choose(g,feedback)]


def breed(dev,line,arm):
    rng=Random(5200+line)
    pop={role:[dna.birth(role,rng) for _ in range(16)] for role in ROLES}
    history=[]
    parents=None
    for t,batch in enumerate(dev.reshape(8,4,6,7,3)):
        design=batch[0]
        exam=batch[1:,:,:,:2].mean(axis=(0,3))
        seed=700000+line*1000+t*50
        paths=[dna.propose(g,design,seed) for g in pop["explorer"]]
        common=[dna.propose(dna.FLAT,design,seed+i+1) for i in range(16)]
        active=[options(p,design,exam) for p in paths]
        panels=[options(p,design,exam) for p in common]
        potential=np.array([min(b) for a,b in active])
        team=np.array([[pair_loss(g,q) for g in pop["judge"]] for q in active])
        neutral=np.array([[pair_loss(g,q)-min(q[1]) for g in pop["judge"]] for q in panels])
        if arm=="independent":
            fitness=dict(explorer=potential,judge=neutral.mean(axis=0))
        else:
            fitness=dict(explorer=(potential+team.mean(axis=1))/2,
                         judge=(neutral.mean(axis=0)+(team-potential[:,None]).mean(axis=0))/2)
        ranks={}
        nxt={}
        ancestry={}
        entry=dict(genomes=pop,parents=parents,sets=paths,common=common,selection={})
        for role in ROLES:
            assigned=list(range(16))
            if arm=="shuffled":
                Random(str((line,t,role))).shuffle(assigned)
            ids=sorted(range(16),key=lambda j:fitness[role][assigned[j]])
            ranks[role]=ids
            entry["selection"][role]=dict(loss=fitness[role].tolist(),credited=assigned,rank=ids)
            if t==7:
                continue
            nxt[role]=[pop[role][i] for i in ids[:2]]
            ancestry[role]=[[i] for i in ids[:2]]
            for _ in range(14):
                a,b=rng.sample(ids[:6],2)
                child,key=dna.cross(role,pop[role][a],pop[role][b],rng)
                nxt[role].append(child)
                ancestry[role].append([a,b,key])
        history.append(entry)
        if t<7:
            pop,parents=nxt,ancestry
    return history,[pop[r][ranks[r][0]] for r in ROLES]


def test(groups,original,designs,exams):
    # Repeated proposal draws reduce luck. Aggregate by breeding line.
    detail=[]
    for i,world in enumerate(designs):
        exam=np.delete(exams,i,axis=0)[...,:2].mean(axis=(0,3))
        for line in range(8):
            explorer,judge=groups["together"][line]
            panels={k:[a,b] for k,(a,b) in ((k,v[line]) for k,v in groups.items())}
            panels.update(uniform=[dna.FLAT,dna.EVEN],explorer_only=[explorer,dna.EVEN],
                          judge_only=[dna.FLAT,judge],swapped=[explorer,groups["together"][(line+1)%8][1]])
            for draw in range(16):
                seed=910000+line*10000+i*100+draw
                paths={}
                for name,(e,j) in panels.items():
                    path=dna.propose(e,world,seed)
                    feedback,loss=options(path,world,exam)
                    idx=dna.choose(j,feedback)
                    paths[name]=path
                    detail.append([name,line,i,draw,min(loss),loss[idx],path[idx]])
                assert paths["uniform"]==paths["judge_only"]
                assert paths["together"]==paths["swapped"]==paths["explorer_only"]
                pick,path=old.develop(original[line],world.shape[:2],lambda p:world[p],seed)
                _,loss=options(path,world,exam)
                detail.append(["original",line,i,draw,min(loss),loss[path.index(pick)],pick])
    summary={}
    for name in sorted({r[0] for r in detail}):
        rows=np.array([r[1:6] for r in detail if r[0]==name])
        scores=[float(rows[rows[:,0]==n,-1].mean()*.03) for n in range(8)]
        summary[name]=dict(best=float(rows[:,-2].mean()*.03),loss=float(np.mean(scores)),
            gap=float((rows[:,-1]-rows[:,-2]).mean()*.03),lines=scores)
    for result in summary.values():
        d=np.subtract(summary["together"]["lines"],result["lines"])
        result.update(wins=int((d< -1e-12).sum()),ties=int((abs(d)<=1e-12).sum()))
    return summary,detail


def run(folder,verify=False):
    def save(name,data):
        path=folder/(name+".json")
        payload=json.dumps(data,allow_nan=False,indent=2 if name in ("results","request","frozen") else None)
        if verify:
            if read(path)!=json.loads(payload):
                raise ValueError(path)
        else:
            path.write_text(payload)
    save("request",dict(request=GOAL,operation="pandora/guilds.py",
                        task="Evolve separate explorers and judges, then coevolve them.",
                        fresh=[12401,12412],lines=8,generations=8,per_role=16,draws=16))
    dev=np.array(read(HOME/"designers/development.json"))
    groups={k:[] for k in ARMS}
    for line in range(8):
        records={}
        for arm in ARMS:
            records[arm],pair=breed(dev,line,arm)
            groups[arm].append(pair)
        assert all(r[0]["genomes"]==records["independent"][0]["genomes"] for r in records.values())
        save(f"line-{line}",records)
    save("frozen",groups)
    original=read(HOME/"designers/frozen.json")["selected"]
    old_exams=read(HOME/"designers/exams.json")
    fresh=np.array(read(HOME/"guild-worlds.json"))
    assert fresh.shape==(12,6,7,3) and np.isfinite(fresh).all()
    results={}
    for name,d,e in [("fresh",fresh,fresh),("motion",old_exams["physical"],old_exams["physical"]),
                     ("memory",old_exams["memory"],old_exams["changed"])]:
        results[name],trials=test(groups,original,np.array(d),np.array(e))
        save(name,trials)
    save("results",results)
    return dict(replayed=verify,loss={k:{a:v["loss"] for a,v in r.items()} for k,r in results.items()})


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
