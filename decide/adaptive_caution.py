"""Outcome-trained caution at the frozen seed-29 gate. Run training before testing."""
import json
import sys
import hashlib
from pathlib import Path
from unittest.mock import patch
import numpy as np
import torch
from torch import nn
from fear_headroom import Reader, transfer, load, CH, WEIGHTS, OUT
from gate_transplant import Body, WD

DEST = OUT/"adaptive"
SEEDS = (11,29,47)
TEST = list(range(65100,65164))
ARMS = ["low","mid","high"]+[f"adaptive{s}" for s in SEEDS]+[f"held{s}" for s in SEEDS]
ALPHA = 1-np.exp(-WD.DT/8)


def model(seed):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(2,6),nn.Tanh(),nn.Linear(6,1),nn.Sigmoid())


def remember(history,fields):
    observation = fields[:,:2,0][:,::-1]  # fear, hunger
    return observation.copy() if history is None else history+ALPHA*(observation-history)


def policy(net,x,mu,sd):
    return net(torch.tensor((x-mu)/sd,dtype=torch.float32)).flatten().detach().numpy()


def decide(history,state):
    if state is None:
        return np.repeat([0.,1.],len(history)//2)
    chunks = np.split(history,len(ARMS))
    n = len(chunks[0])
    out = [np.full(n,w) for w in (0.,.5,1.)]
    mu,sd,nets = state
    for i,net in enumerate(nets):
        out.append(policy(net,chunks[i+3],mu,sd))
    for net in nets:
        out.append(policy(net,np.tile(mu,(n,1)),mu,sd))
    return np.concatenate(out)


class Adjustable(Reader):
    def __init__(self,width,nets,state):
        super().__init__(width,nets)
        self.state = state
        self.mix = np.full(width,.5)
        self.memory = None
        self.log = []
        self.tick = 0

    def step(self,fields):
        # Both the gate and the memory see fields through the previous tick.
        p,p0,_,s0,rest = self.inputs(fields)
        if self.tick and self.tick%200==0:
            self.mix = decide(self.memory,self.state)
            self.log.append(np.column_stack((self.memory,self.mix)))
        baseline = (1-self.mix)*p0+self.mix*s0
        self.raw = transfer(p,p0,baseline)
        self.raw = np.where(self.mix==0,p,self.raw)
        assert np.all((self.raw>=0)&(self.raw<=1))
        self.memory = remember(self.memory,fields)
        self.tick += 1
        return np.column_stack((self.raw,rest))


class Regulated(Body):
    def __init__(self,body,state):
        super().__init__(body,load())
        self.state = state

    def reset(self,width):
        CH.Brain.reset(self,width)
        self.sel = [Adjustable(width,self.nets,self.state)]
        assert self.drives is None and self.fplast is None and isinstance(self.latch,CH.Latch)
        self.ticks = 0


@torch.inference_mode()
def live(body,worlds,spider,state=None):
    assert not WD.HILLS and WD.DT==.1
    n = len(worlds)
    arms = 2 if state is None else len(ARMS)
    m = WD.Meadow(worlds*arms,spider)
    b = Regulated(body,state)
    b.reset(m.W)
    with patch.object(CH,"teacher",side_effect=AssertionError("teacher used")):
        for tick in range(400 if state is None else 1200):
            if tick==200:
                for v in (m.p,m.food,m.sp,m.E,m.alive,b.g,b.sel[0].memory):
                    assert all(np.array_equal(v[:n],a) for a in np.split(v,arms))
                active = m.alive[:n].copy()
                before = m.score()["points"][:n].copy()
            m.step(*b.step(m.obs()))
    logs = np.stack(b.sel[0].log).reshape(-1,arms,n,3)
    scores = {k:a.reshape(arms,n) for k,a in m.score().items()}
    assert all(g.calls==b.ticks for g in b.sel[0].gates.values())
    return active,before,logs,scores


def train(folder):
    folder.mkdir(parents=True,exist_ok=False)
    records = []
    for body in (1,2):
        for spider,worlds in [(True,list(range(64100,64228))),(False,list(range(64228,64292)))]:
            active,before,logs,scores = live(body,worlds,spider)
            diff = scores["points"]-before
            records.extend([[body,int(spider),world,int(active[i]),*logs[0,0,i,:2],*diff[:,i]]
                            for i,world in enumerate(worlds)])
            print("pairs",body,spider,active.sum(),flush=True)
            np.savetxt(folder/"pairs.csv",records,delimiter=",",fmt="%.12g",
                       header="body,spider,world,alive,fear,hunger,low_points,high_points")
    rows = np.array(records)
    rows = rows[rows[:,3]==1]
    x = rows[:,4:6]
    y = .5+.5*np.sign(rows[:,7]-rows[:,6])
    mu,sd = x.mean(0),x.std(0).clip(.01)
    inputs = torch.tensor((x-mu)/sd,dtype=torch.float32)
    target = torch.tensor(y,dtype=torch.float32)
    state = dict(mu=torch.tensor(mu),sd=torch.tensor(sd))
    for seed in SEEDS:
        net = model(seed)
        opt = torch.optim.Adam(net.parameters(),lr=.015,weight_decay=.001)
        for _ in range(300):
            loss = nn.functional.binary_cross_entropy(net(inputs).flatten(),target)
            opt.zero_grad()
            loss.backward()
            opt.step()
        print(seed,len(y),float(loss.detach()),flush=True)
        state[str(seed)] = net.state_dict()
    torch.save(state,folder/"regulators.pt")


def frozen(folder):
    weights = torch.load(folder/"regulators.pt",map_location="cpu",weights_only=True)
    nets = []
    for seed in SEEDS:
        net = model(seed)
        net.load_state_dict(weights[str(seed)])
        nets.append(net.eval().requires_grad_(False))
    return weights["mu"].numpy(),weights["sd"].numpy(),nets


def test(folder):
    state = frozen(folder)
    data = dict(worlds=TEST,arms=ARMS,boards={},sha256=hashlib.sha256(WEIGHTS.read_bytes()).hexdigest())
    for board in (1,2):
        active,before,logs,scores = live(board,TEST,True,state)
        np.savez_compressed(folder/f"body{board}.npz",active=active,before=before,changes=logs)
        data["boards"][board] = {k:v.tolist() for k,v in scores.items()}
        print(board,active.sum(),scores["points"].mean(1),flush=True)
        (folder/"scores.json").write_text(json.dumps(data,indent=1))


if __name__=="__main__":
    folder = Path(sys.argv[2]) if len(sys.argv)>2 else DEST
    {"train":train,"test":test}[sys.argv[1]](folder)
