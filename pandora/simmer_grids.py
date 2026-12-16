"""Simultaneous thought on the archived motion and recall schools."""
from pathlib import Path
import json
import numpy as np
from mendel import simmer_grids as dna
from volumes.simmer_grids import Pool,seed_grids,PAIRS
from .plastic_search import HOME,read

GOAL="Let's do that. Let the explorers have multiple thoughts simultaneously and let them simmer, interfere and reactivate each other through elastic and plastic deformation. Delay judgement and see what emerges. Run it."
ARMS=("delayed","immediate","elastic","isolated","incoherent")


def assemble(task,bank,cards):
    motion=task=="motion"
    x=bank["fresh" if motion else "memory"]
    y=x if motion else bank["changed"]
    graphs=read("neighbours/"+task+"-graphs.json")
    old=read("recursive/"+task+"-traces.json")
    records=[]
    for r in old:
        line,i,draw=r["line"],r["fold"],r["draw"]
        if draw>=4:
            continue
        board=dna.grow(cards[line])
        links=np.array(graphs[line if motion else 3*line+i]["graph"]["edges"],float)
        start=seed_grids(r["prefix"],links,board["shape"])
        records.append((start,r))
    return (board["simmer"],np.array([a for a,r in records]),[r for a,r in records],
            x[...,:2].mean(axis=-1).reshape(len(x),-1),
            np.array([np.delete(y,i,axis=0)[...,:2].mean(axis=(0,3)).ravel()*30 for i in range(len(x))]))


def generate(cfg,initial,prefix,orders,mode,grades=None):
    if (grades is not None)!=(mode=="immediate"):
        raise ValueError("Only immediate feedback can read grades here")
    brain=Pool(cfg,initial)
    batch=np.arange(len(initial))
    used=np.zeros((len(initial),initial.shape[-1]),bool)
    used[batch[:,None],prefix]=True
    paths=[]
    silent=0
    amplitudes=[brain.amplitude()]
    for tick in range(1,cfg["ticks"]+1):
        brain.step(coupled=mode!="isolated",plastic=mode!="elastic")
        if mode=="delayed":
            amplitudes.append(brain.amplitude())
        if tick%cfg["period"]:
            continue
        field=brain.field(coherent=mode!="incoherent")
        field[used]=-1
        order=orders[len(paths)]
        q=order[batch,np.argmax(field[batch[:,None],order],axis=1)]
        silent+=int((field[batch,q]<=1e-14).sum())
        assert not used[batch,q].any()
        used[batch,q]=True
        paths.append(q)
        if grades is not None and tick<cfg["ticks"]:
            initial_mean=grades[batch[:,None],prefix].mean(axis=1)
            brain.receive(q,np.tanh((initial_mean-grades[batch,q])/np.maximum(initial_mean,1e-12)))
    assert np.isfinite(brain.x).all()
    return np.stack(paths,axis=1),np.stack(amplitudes),silent


def returns(cfg,initial,amps):
    # First qualifying return per sheet, always with a complete 12-tick window.
    chosen=np.zeros_like(amps[0],bool)
    events=[]
    brain=Pool(cfg,initial)
    example=None
    for t in range(1,len(amps)-12):
        brain.step()
        np.testing.assert_array_equal(brain.amplitude(),amps[t])
        if t<3:
            continue
        quiet=(amps[t]<.15)&(amps[t-1]<.15)&(amps[:t-1].max(axis=0)>.30)
        peak=amps[t+1:t+13].max(axis=0)
        valid=quiet & (peak>.35) & ~chosen
        chosen|=valid
        for start in range(0,int(valid.sum()),128):
            rows,sites=np.where(valid)
            rows,sites=rows[start:start+128],sites[start:start+128]
            idx=np.arange(len(rows))
            waves={}
            for arm in ("restore","cut","no_rest","frozen"):
                copy=brain.copy(rows)
                if arm=="no_rest":
                    copy.rest.fill(0)
                track=[]
                for _ in range(12):
                    copy.step(coupled=arm!="cut",plastic=arm in ("restore","cut"))
                    track.append(copy.amplitude()[idx,sites])
                waves[arm]=np.array(track).T
            np.testing.assert_allclose(waves["restore"],amps[t+1:t+13,rows,sites].T,atol=1e-12,rtol=0)
            donors={}
            if "spread" in cfg:
                for offset in range(1,10):
                    muted=(sites+offset)%10
                    copy=brain.copy(rows)
                    top=np.zeros(len(rows))
                    for _ in range(12):
                        copy.step(mute=muted)
                        top=np.maximum(top,copy.amplitude()[idx,sites])
                    donors[offset]=top
            for j,(r,s) in enumerate(zip(rows.tolist(),sites.tolist())):
                event=dict(row=r,sheet=s,tick=t,**{k:float(v[j].max()) for k,v in waves.items()})
                if donors:
                    event["muted"]={str((s+k)%10):float(v[j]) for k,v in donors.items()}
                events.append(event)
                if event["cut"]<=.35 and (example is None or event["restore"]-event["cut"]>example["margin"]):
                    example=dict(event=event,margin=event["restore"]-event["cut"],
                                 before=amps[:t+1,r,s].tolist(),waves={k:v[j].tolist() for k,v in waves.items()},
                                 checkpoint={k:getattr(brain,k)[r].tolist() for k in ("x","v","rest")})
    return events,example


def score(path,prefix,grades,held):
    rows=np.arange(len(path))
    ids=np.column_stack([prefix,path])
    winners=[]
    for k in range(5,14):
        candidates=ids[:,:k]
        winners.append(candidates[rows,np.argmin(grades[rows[:,None],candidates],axis=1)])
    winners=np.stack(winners,axis=1)
    return winners,held[rows[:,None],winners],np.minimum.accumulate(held[rows[:,None],ids],axis=1)[:,4:]


def experiment(task,bank,cards):
    cfg,initial,records,dev,exam=assemble(task,bank,cards)
    folds=[r["fold"] for r in records]
    prefix=np.array([r["prefix"] for r in records])
    grades,held=dev[folds],exam[folds]
    orders=np.random.default_rng(12831).random((8,len(records),initial.shape[-1])).argsort(axis=2)
    output={}
    stats={}
    for mode in ARMS+("recursive","uniform"):
        if mode in ARMS:
            path,amp,silent=generate(cfg,initial,prefix,orders,mode,grades if mode=="immediate" else None)
            if mode=="delayed":
                events,example=returns(cfg,initial,amp)
                coupled=[e for e in events if e["cut"]<=.35]
                stats["returns"]=dict(sheets=len(records)*10,returns=len(events),dependent=len(coupled),
                    panels=len({e["row"] for e in coupled}),
                    also_rest=sum(e["frozen"]>.35 and e["no_rest"]<=.35 for e in coupled))
                output["events"]=events
                output["example"]=example
        else:
            path=np.array([[e["p"] for e in r[mode]] for r in records])
            silent=None
        winners,loss,best=score(path,prefix,grades,held)
        output[mode]=dict(paths=path.tolist(),winners=winners.tolist(),loss=loss.tolist())
        stats[mode]=dict(curve=loss.mean(axis=0).tolist(),oracle=float(best[:,-1].mean()),silent=silent,
                         final_lines=loss[:,-1].reshape(8,-1).mean(axis=1).tolist())
    output["addresses"]=[[r["line"],r["fold"],r["draw"]] for r in records]
    return output,stats


def run(folder,verify=False,spread=False):
    def save(name,data):
        path=folder/(name+".json")
        payload=json.dumps(data,allow_nan=False,indent=2 if name in ("request","genome","results") else None)
        if verify:
            if json.loads(payload)!=json.loads(path.read_bytes()):
                raise ValueError(path)
        else:
            path.write_text(payload)
    save("request",dict(request=GOAL,operation="pandora/simmer_spread.py" if spread else "pandora/simmer_grids.py",draws=4,arms=ARMS))
    cards={task:[dna.write(c,spread) for c in children] for task,children in read("recursive/genome.json").items()}
    save("genome",cards)
    stats={}
    with np.load(HOME/"neighbour-responses.npz") as bank:
        for task in ("memory","motion"):
            traces,stats[task]=experiment(task,bank,cards[task])
            save(task,traces)
    save("results",stats)
    return dict(replayed=verify,results={k:{a:v["curve"][-1] if "curve" in v else v for a,v in r.items()} for k,r in stats.items()})


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
