"""Learning recipe neighbourhoods from behaviour, independently of grades."""
from pathlib import Path
import json
import numpy as np
from mendel import neighbours as dna
from mendel.guilds import EVEN,choose
from volumes.neighbours import Graph,Search
from .plastic_search import HOME,read

GOAL="Let's do that. Let the explorers discover for themselves which designs belong near each other based on what their descendants actually do. Let experience deform the topology itself. Run it."


def train(board,worlds,vectors,line):
    body=Search(board)
    n=len(body.ids)
    graph=Graph(n,board["degree"],line)
    scalar=Graph(n,board["degree"],line)
    history=[]
    for i,(scores,v) in enumerate(zip(worlds,vectors,strict=True)):
        seed=1450000+line*100+i
        path=body.panel(scores,seed)
        ids=[body.ids[p] for p in path]
        change=graph.update(ids,[v[p] for p in path])
        scalar.update(ids,[scores[p][:2].mean() for p in path])
        body.links=graph.edges
        body.push(body.load(scores,path))
        history.append(dict(path=path,**change))
        if i==len(worlds)//2:
            state=json.loads(json.dumps(dict(body=body.tissue.save(),graph=graph.save())))
            copy=Search(board)
            copy.restore(state["body"])
            restored=Graph(n,board["degree"],0)
            restored.restore(state["graph"])
            copy.links=restored.edges
            assert copy.panel(scores,seed)==body.panel(scores,seed)
            body,graph=copy,restored
    return body,graph,scalar,dict(history=history,checkpoint=state,graph=graph.save(),
                                   final=body.tissue.save())


def networks(body,graph,scalar,line):
    # All maps have the same number of outgoing edges at each visited site.
    rng=np.random.default_rng(18000+line)
    maps=dict(learned=graph.edges,score=scalar.edges,cut=np.zeros_like(graph.edges))
    for label in ("fixed","random","permuted"):
        maps[label]=np.zeros_like(graph.edges)
    for i,row in enumerate(graph.edges):
        k=int(row.sum())
        if not k:
            continue
        seen=np.flatnonzero(graph.count[i])
        seen=seen[seen!=i]
        maps["random"][i,rng.choice(seen,k,replace=False)]=True
        d=np.linalg.norm(body.origin-body.origin[i],axis=1)
        maps["fixed"][i,np.argsort(d)[1:k+1]]=True
    # Relabel only visited sites, preserving in/out degree distribution.
    active=np.flatnonzero(graph.edges.any(axis=1))
    perm=np.arange(graph.n)
    perm[active]=rng.permutation(active)
    maps["permuted"]=graph.edges[np.ix_(perm,perm)]
    for name,m in maps.items():
        assert not m.diagonal().any()
        if name!="cut":
            np.testing.assert_array_equal(m.sum(axis=1),graph.edges.sum(axis=1))
    return maps


def distances(raw,shape):
    # All unseen exam responses, with corresponding experiences aligned.
    z=raw.reshape(len(raw),int(np.prod(shape)),-1)
    return 1000*np.sqrt(np.mean((z[:,:,None,:]-z[:,None,:,:])**2,axis=(0,3)))


def test(board,body,maps,old,design,held,seed):
    copies={}
    for key,links in {**maps,"old":maps["cut"],"restored":maps["learned"]}.items():
        copy=Search(board)
        copy.deform(np.asarray(old) if key=="old" else body.tissue.rest)
        copy.links=links
        copies[key]=copy
    trials=[]
    for draw in range(16):
        trial={}
        for name,copy in copies.items():
            path=copy.panel(design,seed+draw)
            assert len(set(path))==6
            winner=path[choose(EVEN,[design[p] for p in path])]
            assert winner==min(path,key=lambda p:sum(design[p][:2]))
            trial[name]=dict(path=path,winner=winner,loss=float(held[winner]),
                             best=float(min(held[p] for p in path)))
        assert trial["learned"]==trial.pop("restored")
        trials.append(trial)
    return trials


def school(task,cards,bank):
    motion=task=="motion"
    x=bank["fresh" if motion else "memory"]
    y=x if motion else bank["changed"]
    old=read("plastic-search/"+task+"-material.json")
    if motion:
        training=bank["train"]
        samples=bank["train_vectors"]
        examination=bank["fresh_vectors"]
    else:
        samples=bank["memory_vectors"][:,:,:,:2]
        examination=bank["memory_vectors"][:,:,:,[0,2,3,4,5,6]]
    traces=[]
    lines=[]
    for n,card in enumerate(cards):
        board=dna.grow(card)
        trials=[]
        for i,design in enumerate(x):
            if not motion or i==0:
                if motion:
                    vectors=samples
                    raw=examination
                else:
                    training=[design]*32
                    vectors=[samples[i]]*32
                    raw=np.delete(examination,i,axis=0)
                body,graph,scalar,trace=train(board,training,vectors,n)
                maps=networks(body,graph,scalar,n)
                dist=distances(raw,board["shape"])
                trace["maps"]={k:np.argwhere(m).tolist() for k,m in maps.items()}
                trace["distance"]={k:float(dist[m].mean()) for k,m in maps.items() if m.any()}
                trace["seen"]=int(graph.edges.any(axis=1).sum())
                trace["pruned"]=sum(len(h["pruned"]) for h in trace["history"])
                trace["novel"]=int((maps["learned"] & ~maps["fixed"]).sum())
                traces.append(trace)
            held=np.delete(y,i,axis=0)[...,:2].mean(axis=(0,3))*30
            oldrest=old[n if motion else n*len(x)+i]["shapes"]["plastic"]
            trials.extend(test(board,body,maps,oldrest,design,held,1600000+10000*n+100*i))
        lines.append(trials)
    results={}
    for key in lines[0][0]:
        rows=[r for line in lines for r in line]
        losses=[float(np.mean([r[key]["loss"] for r in line])) for line in lines]
        results[key]=dict(loss=float(np.mean(losses)),lines=losses,
            potential=float(np.mean([r[key]["best"] for r in rows])),
            changed=sum(set(r[key]["path"])!=set(r["cut"]["path"]) for r in rows))
        if key in traces[0]["distance"]:
            results[key]["separation"]=float(np.mean([t["distance"][key] for t in traces]))
    for r in results.values():
        r["learned_wins"]=int(np.sum(np.array(results["learned"]["lines"])<np.array(r["lines"])-1e-12))
    return traces,lines,results


def run(folder,verify=False):
    def save(name,data):
        path=folder/(name+".json")
        payload=json.dumps(data,allow_nan=False,indent=2 if name in ("request","results","genome") else None)
        if verify:
            if json.loads(payload)!=json.loads(path.read_bytes()):
                raise ValueError(path)
        else:
            path.write_text(payload)
    save("request",dict(request=GOAL,operation="pandora/neighbours.py",fresh=[45801,45812],
                        budget=6,draws=16,judge=EVEN))
    cards={task:[dna.write(parent) for parent in rows]
           for task,rows in read("plastic-search/genome.json").items()}
    save("genome",cards)
    results={}
    with np.load(HOME/"neighbour-responses.npz") as bank:
        for task in ("motion","memory"):
            traces,lines,results[task]=school(task,cards[task],bank)
            save(task+"-graphs",traces)
            save(task+"-search",lines)
    save("results",results)
    return dict(replayed=verify,results={t:{k:(v.get("separation"),v["loss"]) for k,v in r.items()}
                                         for t,r in results.items()})


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)

