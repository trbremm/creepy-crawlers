"""Plastic search geometry on previously evolved explorers, with one fixed judge."""
from pathlib import Path
import json
import numpy as np
from mendel import plastic_search as dna
from mendel.guilds import propose,choose,EVEN
from volumes.plastic_search import Surface

HOME=Path(__file__).resolve().parents[1]/"frankenbolt-horizon"
GOAL="Let's do that. Give the explorers plastic hypervolumes and let their experience deform the geometry of their own search space. Keep the evaluator simple. Run it."


def read(name):
    return json.loads((HOME/name).read_bytes())


def live(board,lessons,line):
    body=Surface(board)
    elastic=Surface(board,plastic=False)
    isolated=Surface(board,exchange=False)
    visits=np.zeros(len(body.xyz))
    total=visits.copy()
    trace=[]
    for i,world in enumerate(lessons):
        seed=1450000+100*line+i
        path=body.panel(world,seed)
        load=body.load(world,path)
        for p in path:
            visits[p[0]*world.shape[1]+p[1]]+=1
        total+=load
        for arm in (body,elastic,isolated):
            arm.push(load)
        if i==len(lessons)//2:
            checkpoint=json.loads(json.dumps(body.tissue.save()))
            restored=Surface(board)
            restored.restore(checkpoint)
            assert restored.panel(world,seed)==body.panel(world,seed)
            assert np.array_equal(restored.xyz,body.xyz)
            body=restored
        trace.append(dict(path=path,load=load.tolist(),rest=body.tissue.rest.tolist()))
    # Transplant only the slow geometry into clean copies with empty wave queues.
    rest=body.tissue.rest.copy()
    assert not elastic.tissue.rest.any()
    before=body.tissue.save()
    body.tissue.advance(np.zeros_like(rest),1.)
    assert np.array_equal(body.tissue.rest,rest) and not body.tissue.waves.any()
    simple=.35*total/np.maximum(visits,1)
    cuts=dict(original=0*rest,plastic=rest,elastic=elastic.tissue.rest,
              shifted=np.roll(rest.reshape(board["shape"]),1,axis=1).ravel(),
              isolated=isolated.tissue.rest,simple=simple,restored=rest.copy())
    copies={}
    for k,v in cuts.items():
        copies[k]=Surface(board)
        copies[k].tissue.rest[:]=v
        copies[k].deform(v)
    return copies,dict(history=trace,checkpoint=checkpoint,final=before,visits=visits.tolist(),
                       shapes={k:v.tolist() for k,v in cuts.items()},
                       coordinates=copies["plastic"].xyz.tolist())


def measure(copies,design,held,seed):
    panels={k:s.panel(design,seed) for k,s in copies.items()}
    assert panels["original"]==propose(copies["original"].board["explorer"],design,seed)
    assert panels["original"]==panels["elastic"] and panels["plastic"]==panels["restored"]
    rows={}
    for name,p in panels.items():
        assert len(set(p))==len(p)==6
        winner=p[choose(EVEN,[design[c] for c in p])]
        assert winner==min(p,key=lambda c:sum(design[c][:2]))
        rows[name]=dict(path=p,winner=winner,loss=float(held[winner]),best=float(min(held[c] for c in p)))
    return rows


def summary(lines):
    out={}
    for k in lines[0][0]:
        rows=[r for line in lines for r in line]
        avg=[float(np.mean([r[k]["loss"] for r in line])) for line in lines]
        out[k]=dict(loss=float(np.mean(avg)),lines=avg,
            potential=float(np.mean([r[k]["best"] for r in rows])),
            changed=sum(set(r[k]["path"])!=set(r["original"]["path"]) for r in rows),
            unique=float(np.mean([len(set(p for r in line for p in r[k]["path"])) for line in lines])))
    for item in out.values():
        delta=np.subtract(out["plastic"]["lines"],item["lines"])
        item.update(plastic_wins=int((delta< -1e-12).sum()),ties=int((abs(delta)<=1e-12).sum()))
    return out


def run(folder,verify=False):
    def save(name,data):
        path=folder/(name+".json")
        payload=json.dumps(data,allow_nan=False,indent=2 if name in ("request","results","genome") else None)
        if verify:
            if json.loads(payload)!=json.loads(path.read_bytes()):
                raise ValueError(path)
        else:
            path.write_text(payload)
    save("request",dict(request=GOAL,operation="pandora/plastic_search.py",seeds=[13701,13712],
                        budget=6,draws=16,judge=EVEN))
    founders=[pair[0] for pair in read("guilds/frozen.json")["independent"]]
    cards={task:[dna.write(g,size) for g in founders] for task,size in (("motion",(6,7)),("memory",(5,4)))}
    save("genome",cards)
    dev=np.array(read("designers/development.json"))
    exams=read("designers/exams.json")
    results={}
    for task in cards:
        lines=[]
        traces=[]
        if task=="motion":
            x=y=np.array(read("explorer-worlds.json"))
            assert x.shape==(12,6,7,3)
        else:
            x,y=np.array(exams["memory"]),np.array(exams["changed"])
        for n,card in enumerate(cards[task]):
            board=dna.grow(card)
            trials=[]
            if task=="motion":
                copies,trace=live(board,dev,n)
                traces.append(trace)
            for i,design in enumerate(x):
                if task=="memory":
                    copies,trace=live(board,[design]*32,n)
                    traces.append(trace)
                held=np.delete(y,i,axis=0)[...,:2].mean(axis=(0,3))*30
                for draw in range(16):
                    trials.append(measure(copies,design,held,1600000+n*10000+i*100+draw))
            lines.append(trials)
        results[task]=summary(lines)
        save(task+"-material",traces)
        save(task+"-trials",lines)
    save("results",results)
    return dict(replayed=verify,results={t:{k:v["loss"] for k,v in scores.items()} for t,scores in results.items()})


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
