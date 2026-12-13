"""Terminal-supervision school for an isolated 3D cloud. Run with -m."""
import argparse
import json
from pathlib import Path
import random

import torch
from torch import nn

HERE = Path(__file__).parent
N = 24
ARMS = ("local4","local10","shuffled","linear")
STEPS = 800


def words(n):
    x = torch.arange(2**n)[:,None]
    return (x >> torch.arange(n-1,-1,-1) & 1).float()*2-1


def target(x):
    return ((x>0).sum(1)%2).float()*2-1


def rewire(index,seed):
    # Exchange source ends, retaining in/out degrees and avoiding loops.
    rng = random.Random(seed)
    rows = index.tolist()
    for _ in range(20*index.numel()):
        a,b = rng.sample(range(N),2)
        i,j = rng.randrange(10),rng.randrange(10)
        x,y = rows[a][i],rows[b][j]
        if x!=b and y!=a and x not in rows[b] and y not in rows[a]:
            rows[a][i],rows[b][j] = y,x
    return torch.tensor(rows)


class Cloud(nn.Module):
    def __init__(self,seed,arm):
        super().__init__()
        self.arm = arm
        k = 4 if arm=="local4" else 10
        g = torch.Generator().manual_seed(seed)
        xyz = torch.rand(N,3,generator=g)
        near = torch.cdist(xyz,xyz).argsort(1)[:,1:k+1]
        self.register_buffer("anchor",xyz)
        self.register_buffer("near",near)
        self.register_buffer("source",rewire(near,seed) if arm=="shuffled" else near)
        self.move = nn.Parameter(torch.zeros(N,3))
        self.raw = nn.Parameter(torch.randn(N,10,generator=g)[:,:k].clone()/k**.5)
        self.drive = nn.Parameter(torch.randn(N,generator=g)*.55)
        self.bias = nn.Parameter(torch.randn(N,generator=g)*.15)
        self.read = nn.Parameter(torch.randn(N,generator=g)*.15)
        self.offset = nn.Parameter(torch.zeros(()))

    def positions(self):
        return self.anchor+.15*torch.tanh(self.move)

    def weights(self):
        xyz = self.positions()
        d2 = (xyz[:,None]-xyz[self.near]).square().sum(2)
        # Keep identical local slot gains but exchange their signal sources in the control.
        return torch.zeros(N,N).scatter(1,self.source,self.raw*torch.exp(-1.6*d2))

    def tick(self,h,x,w):
        z = h@w.T + x[:,None]*self.drive + self.bias
        return z if self.arm=="linear" else torch.tanh(z)

    def forward(self,x,h=None):
        w = self.weights()
        if h is None:
            h = torch.zeros(len(x),N)
        for v in x.T:
            h = self.tick(h,v,w)
        return h

    def output(self,h):
        return h@self.read+self.offset


def train(seed,arm,lessons=None):
    net = Cloud(seed,arm)
    rng = torch.Generator().manual_seed(seed+50000)
    opt = torch.optim.Adam(net.parameters(),lr=.025)
    batches = [words(n).repeat(64//2**n,1) for n in range(2,6)]
    losses = []
    for t in range(STEPS):
        if lessons is None:
            x = batches[t%4]
            noisy = x*(.75+.5*torch.rand(x.shape,generator=rng))
        else:
            x = noisy = lessons[t]
        loss = nn.functional.softplus(-target(x)*net.output(net(noisy))).mean()
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),1.)
        opt.step()
        if t%100==99:
            losses.append(round(loss.item(),6))
    return net,losses


def dump(net):
    return {k:v.detach().tolist() for k,v in net.state_dict().items()}


def load(seed,arm,state):
    net = Cloud(seed,arm)
    net.load_state_dict({k:torch.tensor(v) for k,v in state.items()})
    return net.eval()


@torch.no_grad()
def accuracy(net,n):
    x = words(n)
    return (net.output(net(x))*target(x)>0).float().mean().item()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scout",action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    records = []
    for seed in (range(440,442) if args.scout else range(442,448)):
        for arm in ARMS:
            net,losses = train(seed,arm)
            print(seed,arm,[round(accuracy(net,n),3) for n in (2,3,4,5,8,10)],flush=True)
            records.append(dict(seed=seed,arm=arm,loss=losses,state=dump(net)))
    path = HERE/("scout.json" if args.scout else "replication.json")
    path.write_text(json.dumps(records,allow_nan=False)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
