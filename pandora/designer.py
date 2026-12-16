"""Offline breeding of search strategies over two validated developmental grammars."""
import gzip
import json
from pathlib import Path
from random import Random
import numpy as np
from mendel import designer as dna, design_school as growth, horizon_transfer as memory
from volumes.design_school import Junction
from volumes.horizon_transfer import Window
from volumes.oriented import episode
from .composition import ROOT,learn,twin

GOAL="Let's do that. Give the designers their own genomes and let them evolve according to how well their descendants perform on unfamiliar problems. Run it. (Hive 2.0?)"
HOME=ROOT/"frankenbolt-horizon"
MATERIAL=[((1,5),.985),((1,1),.985),((5,5),.985),((1,5),1.),((1,1),1.),((5,5),1.)]
STRUCT=[("none",0)]+[(s,o) for s in ("fixed","surface") for o in range(3)]
BALANCED=dict(structure=2,leap=0,patience=1,risk=.5,economy=0,explore=0)
FLAT=dict(BALANCED,leap=4)


def read(path):
    return json.loads(path.read_bytes())


def physical(seeds,warm,outputs=None):
    parent=read(HOME/"slip/genome.json")
    cards=[[growth.grow(growth.write(parent,w,r,s,o)) for s,o in STRUCT] for w,r in MATERIAL]
    cases=twin(cards[0][0],warm=warm,seeds=seeds)
    return physical_cases(cards,cases,seeds,outputs)


def physical_cases(cards,cases,seeds,outputs=None):
    table=np.zeros((len(seeds),6,7,3))
    for n,c in enumerate(cases):
        assert c["seed"]==seeds[n//2] and c["traction"]==(2.4,.07)[n%2]
        d,m=c["drift"],c["motor"]
        probes=[(x["h"],y["u"]) for x in d for y in m]
        y=np.array(c["hidden"])
        for i,row in enumerate(cards):
            base=learn(row[0],"local",MATERIAL[i][0],d,m,c["seed"])
            for j,board in enumerate(row):
                net=Junction(board)
                for k in (0,1,4,5):
                    net.experience(*probes[k],y[k]-base[k])
                copy=Junction(board)
                copy.rest[:]=net.rest.tolist()
                errors=[]
                for k in (2,3,6,7):
                    delta=copy.predict(*probes[k])
                    assert np.array_equal(delta,net.predict(*probes[k]))
                    if outputs is not None:
                        outputs[n//2,i,j,n%2,len(errors)]=base[k]+delta
                    errors.append(np.sum((base[k]+delta-y[k])**2))
                table[n//2,i,j,n%2]=np.sqrt(np.mean(errors))/.03
                table[n//2,i,j,2]=(0 if j==0 else copy.rest.size/240)
    return table


def recall(outputs=None):
    parent=read(HOME/"fine/genome.json")
    grid=np.zeros((3,5,4,3))
    challenge=grid.copy()
    for n,seed in enumerate((11,29,47)):
        with gzip.open(HOME/"fine"/f"{seed}.json.gz") as f:
            frames=json.load(f)["events"]
        for i,freq in enumerate((5,1,2,3,4)):
            for j,span in enumerate((6,2,3,4)):
                board=memory.grow(memory.edit(parent,freq,span))
                samples=[episode(board,b,a["roots"][1]) for a,b in zip(frames,frames[1:])]
                tissue=Window(board)
                for h,u,p in samples:
                    tissue.write(h,u,p)
                copy=Window(board)
                copy.rest[:]=tissue.rest
                errors=[]
                for mask in (None,5,0,1,2,3,4):
                    diffs=[]
                    for h,u,p in samples[:-3]:
                        cue=np.array(h)
                        if mask is not None:
                            cue[mask]=0
                        for action,pair in zip(u,p):
                            v=copy.recall(cue,action)
                            if outputs is not None:
                                outputs[n,i,j,len(errors),len(diffs)]=v
                            diffs.append(np.sum((v-pair)**2,axis=1).mean())
                    errors.append(np.sqrt(np.mean(diffs))/.03)
                grid[n,i,j]=[errors[0],errors[1],0]
                challenge[n,i,j]=[errors[0],np.mean(errors[2:]),0]
    return grid,challenge


def school(g,design,exam,seed):
    best,path=dna.develop(g,design.shape[:2],lambda p:design[p],seed)
    assert len(set(path))==6
    loss=exam[:,best[0],best[1],:2]
    return dict(child=best,tried=path,loss=float(loss.mean()),components=loss.mean(axis=0).tolist())


def breed(table,line,shuffle):
    r=Random(1700+line)
    population=[dna.birth(r) for _ in range(16)]
    records=[]
    ancestry=[None]*16
    for t,batch in enumerate(table.reshape(8,4,6,7,3)):
        trials=[school(g,batch[0],batch[1:],5000+100*line+t) for g in population]
        order=list(range(16))
        Random(9000+100*line+t).shuffle(order)
        if not shuffle:
            order=list(range(16))
        ranks=sorted(range(16),key=lambda i:trials[order[i]]["loss"])
        records.append(dict(population=population,parents=ancestry,trials=trials,assigned=order,rank=ranks))
        if t==7:
            break
        next_gen=[population[i] for i in ranks[:2]]
        ancestry=[[i] for i in ranks[:2]]
        for _ in range(14):
            a,b=r.sample(ranks[:6],2)
            child,key=dna.cross(population[a],population[b],r)
            ancestry.append([a,b,key])
            next_gen.append(child)
        population=next_gen
    return records,population[ranks[0]]


def same(a,b,tol=1e-9):
    """Equal records, floats within tol: numpy and libm differ in the last bit across machines."""
    if isinstance(a,dict):
        return isinstance(b,dict) and a.keys()==b.keys() and all(same(a[k],b[k],tol) for k in a)
    if isinstance(a,list):
        return isinstance(b,list) and len(a)==len(b) and all(same(x,y,tol) for x,y in zip(a,b))
    if isinstance(a,float) or isinstance(b,float):
        return (isinstance(a,(int,float)) and isinstance(b,(int,float)) and not isinstance(a,bool)
                and abs(a-b)<=tol*max(1.0,abs(a),abs(b)))
    return a==b


def run(folder,verify=False):
    def check(name,data):
        path=folder/(name+".json")
        raw=json.dumps(data,allow_nan=False,sort_keys=True,indent=2 if name!="lineage" else None)
        if verify:
            if not same(json.loads(raw),read(path)):
                raise ValueError(path)
        else:
            path.write_text(raw)
    check("request",dict(request=GOAL,operation="pandora/designer.py",evolution=[8001,8032],
                         final=[9101,9112],memory=[11,29,47]))
    dev=physical(list(range(8001,8033)),2)
    check("development",dev.tolist())
    lines=[]
    groups=dict(selected=[],shuffled=[],founders=[],balanced=[],random=[])
    for line in range(8):
        record,winner=breed(dev,line,False)
        noise,control=breed(dev,line,True)
        assert record[0]["population"]==noise[0]["population"]
        lines.append(dict(selected=record,shuffled=noise))
        for k,g in zip(groups,(winner,control,record[0]["population"][0],BALANCED,FLAT)):
            groups[k].append(g)
    check("lineage",lines)
    check("frozen",groups)
    fresh=physical(list(range(9101,9113)),3)
    known,missing=recall()
    check("exams",dict(physical=fresh.tolist(),memory=known.tolist(),changed=missing.tolist()))
    results={}
    for task,design,exam in (("motion",fresh,fresh),("memory",known,missing)):
        details={}
        for name,group in groups.items():
            rounds=[]
            for line,g in enumerate(group):
                folds=[]
                for i in range(len(design)):
                    hold=np.delete(exam,i,axis=0)
                    folds.append(school(g,design[i],hold,12000+100*line+i))
                rounds.append(folds)
            details[name]=rounds
        check(task,details)
        scores={k:np.array([[f["components"] for f in line] for line in rows]).mean(axis=1)
                for k,rows in details.items()}
        results[task]={k:dict(loss=float(v.mean()),components=v.mean(axis=0).tolist(),
                       selected_wins=int((scores["selected"].mean(axis=1)<v.mean(axis=1)).sum()),
                       paired=(scores["selected"]-v).mean(axis=1).tolist()) for k,v in scores.items()}
    check("results",results)
    return dict(replayed=verify,results=results)


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
