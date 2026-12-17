"""Two temporal neighborhoods, identical sensory repertoire. Labels stay here."""
import json
import math
import torch
from mendel import chorus
from pandora.chord_receiver import Sources, collect, Receiver
from volumes.question_angle import grow, fork


def world(test):
    ids = torch.cartesian_prod(*[torch.arange(16)]*3)
    ids = ids[ids.sum(1)%2 == int(test)]
    q = ids.sum(1, keepdim=True)-3*ids[:, 1:]
    y = 2*((q+4)%16 < 8).long()-1
    assert (y.T @ y)[0, 1] == 0
    for j in range(3):
        a,b = ids.T[[j-1,j]]
        assert not torch.zeros(256,2,dtype=torch.long).index_add_(0,16*a+b,y).any()
    return ids+16*torch.tensor([0,1,0])+32*int(test), y


def activity(seed, board, test):
    ids, y = world(test)
    src = Sources(seed)
    r = Receiver(board, len(ids))
    trace = torch.zeros(len(ids), 195)
    for _ in range(96):
        incoming = r.wire[0].clone()
        r.step(collect(src.tick(), ids))
        trace += .08*(torch.cat((r.x, incoming), 1)-trace)
    return trace.double(), y


def score(x, y):
    # Sign symmetry is scored after all responses, never used for wiring.
    return [int((x.sign().long() @ t).abs()) for t in y.T]


def measure(x, y):
    return dict(contrast=score(x,y), mean_abs=float(x.abs().mean()),
                ties=int((x==0).sum()), positive=int((x>0).sum()))


@torch.no_grad()
def trial(seed, out):
    board = chorus.grow(chorus.write(points=192, seed=seed, arms=["fixed"], fixed_gains=(.85,)))
    x,y = activity(seed, board, False)
    z,t = activity(seed, board, True)
    rng = torch.Generator().manual_seed(seed)
    perm = torch.randperm(len(x), generator=rng)
    weights, drives = [], []
    rows = {}
    for i, key in enumerate(("B","C","shuffle")):
        order = perm if i==2 else perm[y[perm,i].argsort(stable=True)]
        center,w = grow(x[order,:192])
        weights.append(w)
        d = (z[:,:192]-center) @ w
        drives.append(d)
        base,v = grow(x[order,192:])
        rows[key] = dict(volume=measure(d,t), direct=measure((z[:,192:]-base)@v,t))
    angle = math.degrees(math.acos(abs(float(torch.cosine_similarity(*weights[:2],dim=0)))))
    for i,key in enumerate(rows):
        arms = [fork(board,seed,chunk) for chunk in drives[i].split(256)]
        for j,name in enumerate(("return","cut")):
            rows[key][name] = {k:measure(torch.cat([a[j][k] for a in arms]),t)
                               for k in arms[0][j]}
    print(seed, angle, [v["volume"]["contrast"] for v in rows.values()],flush=True)
    return dict(seed=seed,n=len(t),degrees=angle,restart=True,rows=rows)


def main(out,seeds):
    torch.set_num_threads(1)
    out.mkdir(parents=True,exist_ok=True)
    results = [trial(seed,out) for seed in seeds]
    (out/"angles.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf8")
