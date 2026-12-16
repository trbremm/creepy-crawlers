"""Distinguish return of the original spatial pattern from a rise in power."""
from pathlib import Path
import sys,json
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from pandora.simmer_grids import assemble,Pool,HOME,read


def audit(task,bank):
    cfg,initial,records,dev,exam=assemble(task,bank,read("simmer-spread/genome.json")[task])
    saved=read("simmer-spread/"+task+".json")
    pool=Pool(cfg,initial)
    states=[initial]
    for _ in range(cfg["ticks"]):
        pool.step()
        states.append(pool.x.copy())
    events=[]
    for e in saved["events"]:
        if e["cut"]>.35 or min(e["muted"].values())>.35:
            continue
        r,s,t=e["row"],e["sheet"],e["tick"]
        seed=initial[r,s]
        x=np.array([v[r,s] for v in states])
        amp=np.linalg.norm(x,axis=1)/np.linalg.norm(seed)
        i=t+1+int(np.argmax(amp[t+1:t+13]))
        assert abs(amp[i]-e["restore"])<1e-10
        similarity=float(x[i]@seed/(np.linalg.norm(x[i])*np.linalg.norm(seed)))
        sender=min(e["muted"],key=e["muted"].get)
        events.append(dict(row=r,sheet=s,tick=t,peak_tick=i,similarity=similarity,
                           sender=sender,muted=e["muted"][sender],peak=e["restore"],
                           low=amp[t-1:t+1].tolist(),rest=e["frozen"]>.35>=e["no_rest"]))
    strong=[e for e in events if e["similarity"]>=.8]
    print(task,len(events),"signed shape",len(strong),"also rest",sum(e["rest"] for e in strong),
          "sign invariant",sum(abs(e["similarity"])>=.8 for e in events))
    print(max(strong,key=lambda e:e["peak"]-e["muted"]) if strong else None)
    return events


if __name__=="__main__":
    with np.load(HOME/"neighbour-responses.npz") as bank:
        results={t:audit(t,bank) for t in ("motion","memory")}
    path=HOME/"simmer-spread/shape.json"
    if "--save" in sys.argv:
        path.write_text(json.dumps(results,indent=2))
    else:
        assert results==json.loads(path.read_bytes())

