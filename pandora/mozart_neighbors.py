"""One stream per world. Only the harness knows which relations recur."""
import json
import math
import torch
from mendel import chorus
from pandora.mozart_angles import activity, world
from volumes.neighbor_angles import center, train, regional


def schedule(y, perm, mode):
    if mode == "random":
        return perm
    t = torch.arange(len(y))
    code = (t//16%2)*2 + t//4%2
    labels = (y[:,0]+1)+(y[:,1]+1)//2
    if mode == "exchange":
        labels = (y[:,1]+1)+(y[:,0]+1)//2
    order = torch.empty_like(perm)
    for k in range(4):
        order[code==k] = perm[labels[perm]==k]
    assert torch.equal(order.sort().values,t)
    return order


def assess(z,w,y,outputs=None):
    if outputs is None:
        outputs = z @ w
    scores = 50+50*(outputs.sign().T @ y.double()).abs()/len(y)
    pair = max(min(scores.diag()),min(scores.flip(0).diag()))
    cosine = abs(float(torch.cosine_similarity(*w.T,dim=0)))
    return dict(matrix=scores.tolist(), weaker=float(pair),
                correlation=abs(float(torch.corrcoef(outputs.T)[0,1])),
                degrees=math.degrees(math.acos(min(1.,cosine))),
                positive=(outputs>0).sum(0).tolist())


def trial(seed,states):
    x,z = states
    y,t = [world(i)[1] for i in (False,True)]
    mean,sd = center(x)
    x,z = (x-mean)/sd,(z-mean)/sd
    rng = torch.Generator().manual_seed(seed)
    perm,shuffle,redirect = [torch.randperm(len(x),generator=rng) for _ in range(3)]
    initial = torch.randn(192,2,generator=rng,dtype=x.dtype)/math.sqrt(192)
    results = {}
    for mode in ("mixed","exchange","random"):
        stream = x[schedule(y,perm,mode)]
        rows = dict(regional=assess(z,regional(stream),t),fixed=assess(z,initial,t))
        for arm in ("live","cut","shuffle"):
            w,g = train(stream,initial,arm,shuffle)
            effective = w.clone()
            effective[:,1] -= g*w[:,0]
            if arm == "shuffle":
                out = z @ w
                out[:,1] -= g*out[redirect,0]
                rows[arm] = assess(z,w,t,out)
            else:
                rows[arm] = assess(z,effective,t)
            rows[arm]["gain"] = float(g)
            if arm == "live":
                rows["opened"] = assess(z,w,t)
        results[mode] = rows
    print(seed,results["mixed"]["live"],flush=True)
    return dict(seed=seed,results=results)


def generate(seed):
    board = chorus.grow(chorus.write(points=192,seed=seed,arms=["fixed"],fixed_gains=(.85,)))
    return [activity(seed,board,i)[0][:,:192] for i in (False,True)]


def main(out,seeds,loader=generate):
    torch.set_num_threads(1)
    rows = [trial(seed,loader(seed)) for seed in seeds]
    out.mkdir(parents=True,exist_ok=True)
    (out/"neighbors.json").write_text(json.dumps(rows,indent=2)+"\n",encoding="utf8")
