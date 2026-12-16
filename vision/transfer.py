"""Frozen eye transfer on recorded animal traces. Run python -B vision/transfer.py."""
import json
from pathlib import Path
import subprocess
import torch
import eye
from stack import Stack


def fold(ring, signal, cut=False):
    # Every source column has the same state. Sum its contributions to
    # column zero before applying tanh. Keep the listener's self term.
    k = eye.K
    blocks = ring.W[:k].reshape(k, ring.N, k)
    w = blocks[:,0] if cut else blocks.sum(1)
    h = torch.zeros(len(signal), k)
    out = []
    for x in signal.T:
        drive = x[:,None]*ring.gin[:k,0]+ring.bias[:k]
        a = eye.W2.ALPHA
        h = (1-a)*h+a*torch.tanh(ring.A[:k]*h+h@w.T+drive)
        out.append(h@ring.ro[:k]+ring.c[0])
    return torch.stack(out,1)


def traces(data):
    groups = {}
    gap = [torch.tensor(g["rows"]) for g in data["gaps"]]
    groups["whisker"] = [.2+.6*v[:,i] for v in gap for i in range(4)]
    for stride in (1,10,25):
        groups[f"scent x{stride}"] = [.2+.6*v[::stride,4] for v in gap]
    groups["gyro"] = [.5+torch.tensor(g["values"])/10 for g in data["gyro"]]
    groups["steady"] = [torch.full((100,),x) for x in (.2,.5,.8)]
    return groups


@torch.no_grad()
def test(data,seed):
    ring = Stack([eye.load(f"glam_s{seed}",seed)],6,1,jitter=False)
    groups = traces(data)
    rows = sum(groups.values(),[])
    warm = 20
    x = torch.zeros(len(rows),warm+max(map(len,rows)))
    for i,v in enumerate(rows):
        x[i,:warm] = v[0]
        x[i,warm:warm+len(v)] = v
        x[i,warm+len(v):] = v[-1]
    assert x.min()>=0 and x.max()<=1
    full = ring.run(x[:,:,None,None].expand(-1,-1,6,1))[:,:,0]
    y = fold(ring,x)
    error = (full-y[:,:,None]).abs().max()
    cut = (fold(ring,x,True)-y).abs().max()
    print("seed",seed,"max fold error",float(error),"cut",float(cut))
    assert error<1e-4 and cut>.01
    opposed = torch.full((1,40,6,1),.5)
    opposed[:,20:,0,0] += .2
    opposed[:,20:,3,0] -= .2
    spread = ring.run(opposed)[0,20,0]
    print("opposite pulse",spread[0].item(),spread[3].item())
    assert spread[0]>.1 and spread[3]<-.1
    index = 0
    for name,group in groups.items():
        outputs = [y[index+i,warm+1:warm+len(v)] for i,v in enumerate(group)]
        index += len(group)
        z = torch.cat(outputs)
        if name=="steady":
            print(name,"max abs",float(z.abs().max()))
            continue
        d = torch.cat([(4*v.diff()).clamp(-1,1) for v in group])
        corr = torch.corrcoef(torch.stack([z,d]))[0,1].item()
        big = d.abs()>.1
        print(name,"corr",round(corr,3),"events",int(big.sum()),
              "sign",round(float((z[big]*d[big]>0).float().mean()),3) if big.any() else "-")
        if name=="gyro":
            # Use the same change threshold as MidRoll, 0.8 rad/s per tick.
            for label,series in (("eye",outputs),("difference",[4*v.diff() for v in group])):
                hits = false = 0
                for g,o in zip(data["gyro"],series):
                    if g["side"]:
                        hits += int((g["side"]*o[34:44]).max()>.32)
                    else:
                        false += int(o.abs().max()>.32)
                print(label,"signed brush in 10 ticks",hits,"/18, clean trips flagged",false,"/9")
    # Reverse exactly the same samples. These are overlapping windows,
    # not independent new journeys.
    windows = [v[i::25] for v in groups["scent x1"] for i in range(25)]
    windows += [v.flip(0) for v in windows]
    longest = max(map(len,windows))
    signal = torch.stack([torch.cat([v[:1].expand(warm),v,
                        v[-1:].expand(longest-len(v))]) for v in windows])
    direct = fold(ring,signal)[:,warm+1:]
    paired = (direct-fold(ring,1-signal)[:,warm+1:])/2
    change = signal[:,warm:].diff(dim=1)*4
    for label,out in (("single",direct),("paired",paired)):
        for sign in (1,-1):
            mask = sign*change>.1
            print(label,sign,int(mask.sum()),round(float((sign*out[mask]>0).float().mean()),3))


if __name__=="__main__":
    data = json.loads(subprocess.check_output(["node",Path(__file__).with_name("transfer-traces.mjs")]))
    for seed in (2,3,4):
        test(data,seed)
