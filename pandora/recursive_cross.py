"""Archive-based recursive search. The only active judge is the fixed equal mean."""
import json
from pathlib import Path
import numpy as np
from mendel import recursive_cross as dna
from mendel.guilds import EVEN,choose
from volumes.recursive_cross import Thought
from .plastic_search import HOME,read

GOAL="Test recursive moiré grids"
ARMS=("recursive","forget","one","shuffle","uniform")


def trial(board,graph,prefix,design,signals,orders,mode,check=False):
    grades=[float(design[p,:2].mean()) for p in prefix]
    brain=Thought(board,graph,prefix,grades,mode)
    events=[]
    for t,(order,perm) in enumerate(orders):
        proposal=brain.propose(order,perm)
        info,grid,plain=proposal
        p=info["p"]
        assert p not in brain.path
        if check:
            info["grid"]=grid.tolist()
            info["shallow"]=plain.tolist()
        ids=brain.path+[p]
        brain.experience(proposal,float(design[p,:2].mean()),signals[ids])
        info["winner"]=ids[choose(EVEN,[design[q] for q in ids])]
        assert info["winner"]==min(ids,key=brain.grades.__getitem__)
        events.append(info)
        if check and t==3:
            state=json.loads(json.dumps(brain.save()))
            restored=Thought(board,graph,prefix,grades,mode)
            restored.restore(state)
            assert restored.save()==state
            assert restored.propose(*orders[t+1])[0]==brain.propose(*orders[t+1])[0]
            brain=restored
    assert len(set(brain.path))==13
    return events


def measure(rows,exam):
    # No evaluation feedback enters a path, even between generations.
    losses=[]
    best=[]
    for row in rows:
        held=exam[row["fold"]]
        prefix=row["prefix"]
        winner=row["start"]
        line_loss=[]
        line_best=[]
        for arm in ARMS:
            events=row[arm]
            ids=prefix+[e["p"] for e in events]
            line_loss.append(held[[winner]+[e["winner"] for e in events]])
            line_best.append(np.minimum.accumulate(held[ids])[4:])
        losses.append(line_loss)
        best.append(line_best)
    losses=np.array(losses)
    best=np.array(best)
    out={}
    for i,arm in enumerate(ARMS):
        own=losses[:,i]
        paired=losses[:,0,-1]-own[:,-1]
        delta=paired.reshape(8,-1).mean(axis=1)
        out[arm]=dict(curve=own.mean(axis=0).tolist(),oracle=best[:,i].mean(axis=0).tolist(),
                     average=float(own[:,1:].mean()),wins=int((paired < -1e-10).sum()),
                     losses=int((paired>1e-10).sum()),lines=int((delta < -1e-10).sum()))
    events=[e for row in rows for e in row["recursive"]]
    deep=[(row,e) for row in rows for e in row["recursive"] if e["depth"]>=3 and e["p"]!=e["short"]]
    def comparison(item):
        row,e=item
        return exam[row["fold"]][e["p"]]-exam[row["fold"]][e["short"]]
    return dict(scores=out,calls=len(events),active=sum(e["hit"] for e in events),
        depth=[sum(e["depth"]==i for e in events) for i in range(9)],
        immediate=sum(e["cut"]!=e["p"] for e in events),
        deep=len(deep),new=sum(e["novel"] for r,e in deep),
        kept=sum(e["winner"]==e["p"] for r,e in deep),
        better=sum(bool(comparison(x)<-1e-10) for x in deep),
        worse=sum(bool(comparison(x)>1e-10) for x in deep),
        distinct=len({e["p"] for r,e in deep if e["novel"]}))


def school(task,cards,bank):
    motion=task=="motion"
    x=bank["fresh" if motion else "memory"]
    y=x if motion else bank["changed"]
    raw=bank["fresh_vectors"] if motion else bank["memory_vectors"][:,:,:,:2]
    graph=read("neighbours/"+task+"-graphs.json")
    archived=read("neighbours/"+task+"-search.json")
    first=read("crossing/"+task+"-trials.json")["outside"]
    rows=[]
    for line,card in enumerate(cards):
        board=dna.grow(card)
        n=int(np.prod(board["shape"]))
        for fold,world in enumerate(x):
            g=graph[line if motion else 3*line+fold]["graph"]
            design=world.reshape(n,3)
            signals=raw[fold].reshape(n,-1)
            for draw in range(16):
                old=archived[line][fold*16+draw]["learned"]
                prefix=[i*board["shape"][1]+j for i,j in old["path"][:5]]
                seed=413000+10000*line+100*fold+draw
                rng=np.random.default_rng(seed)
                orders=[(rng.permutation(n),rng.permutation(n)) for _ in range(board["rounds"])]
                row=dict(line=line,fold=fold,draw=draw,prefix=prefix,
                    start=prefix[choose(EVEN,[design[q] for q in prefix])])
                for arm in ARMS:
                    row[arm]=trial(board,g,prefix,design,signals,orders,arm,check=draw==0 and arm=="recursive")
                expected=first[len(rows)]["arms"]["cross"]["p"]
                assert all(row[k][0]["p"]==expected for k in ARMS[:-1])
                assert row["recursive"][1]["p"]==row["one"][1]["p"]
                rows.append(row)
    exam=[np.delete(y,i,axis=0)[...,:2].mean(axis=(0,3)).ravel()*30 for i in range(len(x))]
    return rows,measure(rows,exam)


def run(folder,verify=False):
    def save(name,data):
        path=folder/(name+".json")
        payload=json.dumps(data,allow_nan=False,indent=2 if name!="motion-traces" and name!="memory-traces" else None)
        if verify:
            if json.loads(payload)!=json.loads(path.read_bytes()):
                raise ValueError(path)
        else:
            path.write_text(payload)
    save("request",dict(request="Let's do that. Let the explorers retain the resulting moiré patterns as new grids and use them recursively to discover new possibilities. See if useful discoveries accumulate across generations of thought. Run it.",operation="pandora/recursive_cross.py",arms=ARMS,judge=EVEN))
    cards={task:[dna.write(c) for c in children] for task,children in read("crossing/genome.json").items()}
    save("genome",cards)
    stats={}
    with np.load(HOME/"neighbour-responses.npz") as bank:
        for task in ("memory","motion"):
            rows,stats[task]=school(task,cards[task],bank)
            save(task+"-traces",rows)
    save("results",stats)
    return dict(replayed=verify,final={k:{a:v["curve"][-1] for a,v in r["scores"].items()} for k,r in stats.items()})


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
