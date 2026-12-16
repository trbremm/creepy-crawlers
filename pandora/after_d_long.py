"""Longer follow-up for seed 11, window 1, picked in the preceding experiment."""
import gzip,json
import numpy as np
from .after_d import ROOT,SOURCE,Chain,recall_chain,identify,ORDERS,period,save

P=ROOT/"frankenbolt-after-d"


def follow(board,events,j):
    cues=[dict(history=e["history"],action=e["action"]) for e in events]
    h=Chain(board)
    for e in events:h.experience(e)
    for i in ORDERS[j]:h.rehearse(cues[i])
    bank=np.array([h.source.read(cue) for cue in cues])
    h.start(cues[0])
    direction=h.trace.copy()
    for _ in range(3):h.advance()
    with gzip.open(P/f"11-1-{j}.json.gz") as f:original=json.load(f)
    copies=[]
    for eps in (1e-6,1e-8):
        other=Chain(board)
        other.transplant(h)
        other.links[:]=h.links
        other.trace=h.trace+direction*eps
        copies.append((eps,other))
    labels=[]
    slopes=[]
    distances=[]
    states=[]
    for t in range(8192):
        k,v=h.advance()
        if t<1024:np.testing.assert_array_equal(v,original["vectors"][t])
        labels.append("ABCD?"[identify(v,bank)])
        distances.append(float(np.linalg.norm(v-bank[1])/np.linalg.norm(bank[1])))
        states.append(h.trace)
        growth=[]
        for eps,other in copies:
            other.advance()
            delta=other.trace-h.trace
            d=np.linalg.norm(delta)
            growth.append(float(np.log(max(1e-16,d/eps))))
            other.trace=h.trace+eps*(delta/d if d else direction)
        slopes.append(growth)
    slopes=np.array(slopes)
    return dict(order=j,labels="".join(labels),period=period(np.array(states[-192:])),
                last_B_relative_error=distances[-1],
                log_growth_per_step=slopes[1024:].mean(axis=0).tolist(),
                blocks=slopes.reshape(8,1024,2).mean(axis=1).tolist())


if __name__=="__main__":
    with gzip.open(SOURCE/"11.json.gz") as f:events=json.load(f)["events"][1:5]
    board=recall_chain.grow(json.loads((P/"genome.json").read_bytes()))
    result=[]
    for j in (0,1):
        row=follow(board,events,j)
        print(j,row["period"],row["log_growth_per_step"],row["last_B_relative_error"],flush=True)
        result.append(row)
    path=P/"long.json"
    if path.exists():assert json.loads(path.read_bytes())==result
    else:save(path,result)
