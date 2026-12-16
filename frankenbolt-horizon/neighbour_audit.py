"""Check incremental rewiring, topology cuts, and a controlled equal-grade counterexample."""
from pathlib import Path
import json
import sys
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from volumes.neighbours import Graph
from pandora.neighbours import read,distances

def check_rule():
    # Opposite responses have equal error against zero.
    g=Graph(4,1,7)
    values=np.array([[1.,0.],[-1.,0.],[.9,0.],[-.9,0.]])
    g.update([0,1,2,3],values)
    assert np.argmax(g.edges[0])==2 and np.argmax(g.edges[1])==3
    g.update([0,1,2,3],values[[0,1,3,2]])
    changed=g.update([0,1,2,3],values[[0,1,3,2]])
    assert np.argmax(g.edges[0])==3 and np.argmax(g.edges[1])==2
    print("Equal-grade reversal passed")


def audit(task,raw):
    traces=read("neighbours/"+task+"-graphs.json")
    print(task)
    examples=[]
    for n,t in enumerate(traces):
        motion=task=="motion"
        width=7 if motion else 4
        size=42 if motion else 20
        g=Graph(size,3,n if motion else n//3)
        v=raw["train_vectors"] if motion else [raw["memory_vectors"][n%3,:,:,:2]]*32
        for h,x in zip(t["history"],v,strict=True):
            ids=[p[0]*width+p[1] for p in h["path"]]
            changes=g.update(ids,[x[tuple(p)] for p in h["path"]])
            assert all(h[k]==changes[k] for k in changes)
        assert g.save()==t["graph"]
        assert np.all(g.count[g.edges]>0) and not g.edges.diagonal().any()
        assert np.max(g.edges.sum(axis=1))<=3
        assert t["maps"]["learned"]==np.argwhere(g.edges).tolist()
        assert all(len(v)==int(g.edges.sum()) for k,v in t["maps"].items() if k!="cut")
        if motion:
            dist=distances(raw["fresh_vectors"],(6,7))
            for a,b in t["maps"]["learned"]:
                if [a,b] not in t["maps"]["fixed"] and g.count[a,b]>=3 and abs(a//7-b//7)>=3 and a%7!=b%7:
                    examples.append((round(float(dist[a,b]),5),n,divmod(a,7),divmod(b,7),int(g.count[a,b])))
    print("visited, edges, pruned, outside cylinder",*[sum(x[k] if k!="edges" else len(x["maps"]["learned"]) for x in traces) for k in ("seen","edges","pruned","novel")])
    if examples:
        print("Distant pairs",sorted(examples)[:4])
    for name,r in read("neighbours/results.json")[task].items():
        print(name,*[round(r.get(k,0),4) for k in ("separation","loss","potential","changed","learned_wins")])

if __name__=="__main__":
    check_rule()
    with np.load(root/"frankenbolt-horizon/neighbour-responses.npz") as data:
        for task in ("motion","memory"):
            audit(task,data)

# Post-test diagnostic. Match available partners, then ask what the best
# possible three links could achieve under that same constraint.
def availability(task,data):
    from pandora.neighbours import dna
    cards=read("neighbours/genome.json")[task]
    measures=[]
    for n,t in enumerate(read("neighbours/"+task+"-graphs.json")):
        motion=task=="motion"
        v=data["fresh_vectors"] if motion else np.delete(data["memory_vectors"][:,:,:,[0,2,3,4,5,6]],n%3,axis=0)
        board=dna.grow(cards[n if motion else n//3])
        xyz=np.array(board["xyz"])
        fixed=np.linalg.norm(xyz[:,None]-xyz,axis=2)
        dist=distances(v,board["shape"])
        graph=t["graph"]
        rows=[]
        for i,adj in enumerate(graph["edges"]):
            if not any(adj):
                continue
            seen=np.flatnonzero(graph["count"][i])
            seen=seen[seen!=i]
            available=seen[np.argsort(fixed[i,seen])[:3]]
            rows.append([dist[i,adj].mean(),dist[i,available].mean(),
                         np.sort(dist[i,seen])[:3].mean(),np.sort(dist[i])[1:4].mean()])
        measures.append(np.mean(rows,axis=0))
    print(task,"learned, fixed on seen, best seen, best unrestricted",np.mean(measures,axis=0))

if __name__=="__main__":
    with np.load(root/"frankenbolt-horizon/neighbour-responses.npz") as data:
        for task in ("motion","memory"):
            availability(task,data)
