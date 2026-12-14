"""Pilot for the two meadow gates. Run from the repository root with Python and torch."""
import json
import os
from pathlib import Path
import time
import numpy as np
import torch
from torch import nn
import select_school as S
from select_school import CH, WD, DN, SC

OUT = Path(__file__).parent / "results" / os.environ.get("GATE_RUN","attention_gates")
SEEDS = (11, 29, 47)
KINDS = ("volume", "mlp", "attention", "spatial")
STEPS = 1200
torch.set_num_threads(1)


def record(start, count, driver):
    seeds = list(range(start, start+count))
    m = WD.Meadow(seeds)
    brain = S.RandGates(start) if driver == "rand" else CH.Brain(driver, 1)
    brain.reset(count)
    data = []
    for _ in range(round(WD.SECS / WD.DT)):
        o = m.obs()
        b = brain.b if driver == "rand" else brain
        fear = b.fear.copy()
        a, speed = brain.step(o)
        data.append(np.stack([*b.dr, fear, b.last["held"]], 1)*m.alive[:, None])
        m.step(a, speed)
    return np.stack(data, 1).astype("float32")


def teacher(x):
    y = CH.teacher(*np.moveaxis(x,-1,0))
    return torch.tensor(np.stack(y,-1), dtype=torch.float32)


class Attn(nn.Module):
    """Two field tokens. One head, residual mixing and a shared feed-forward sublayer."""
    def __init__(self, spatial):
        super().__init__()
        self.encode = nn.Linear(2,4)
        self.pos = nn.Parameter(torch.randn(2,4)*.3)
        self.qkv = nn.Linear(4,12,bias=False)
        self.mix = nn.Linear(4,4,bias=False)
        self.ff = nn.Sequential(nn.LayerNorm(4), nn.Linear(4,5), nn.GELU(), nn.Linear(5,4))
        self.read = nn.Linear(4,1)
        # Input field slices at z=0 and z=2. Sigma 1.5 slice spacings.
        z = torch.tensor([0.,2.])
        self.register_buffer("bias", -(z[:,None]-z[None,:]).square()/(2*1.5**2)*float(spatial))

    def forward(self, x):
        h = self.encode(x.reshape(-1,2,2)) + self.pos
        q,k,v = self.qkv(h).chunk(3,-1)
        weights = (q @ k.transpose(-2,-1)*.5 + self.bias).softmax(-1)
        h = h + self.mix(weights @ v)
        return self.read(h + self.ff(h)).squeeze(-1).sigmoid()


def make(kind, seed):
    torch.manual_seed(seed)
    if kind == "volume":
        return nn.ModuleList([SC.Part(seed), SC.Part(seed+100)])
    if kind == "mlp":
        return nn.Sequential(nn.Linear(4,20), nn.Tanh(), nn.Linear(20,2), nn.Sigmoid())
    assert kind in ("attention","spatial")
    return Attn(kind=="spatial")


def strips(parts, m, seed):
    rng = np.random.default_rng(seed)
    return [DN.DenseStrip([None,p,None],m,True,rng,sigma=.05) for p in parts]


def volume_seq(cells, x):
    f = x.reshape(*x.shape[:2],2,2)
    result = []
    for st in cells:
        h = st.zeros(len(x))
        out = []
        for tick in f.unbind(1):
            h, ar = st.step(h,tick)
            out.append(ar[:,1,0])
        result.append(torch.stack(out,1))
    return torch.stack(result,-1)


def field_matrix(m, seed):
    # Reconstruct the two arrows using the actual shelf field encoder/readout.
    st = strips([SC.Part(0).part(True)],m,seed)[0]
    return st.arrows(st.fw.reshape(st.N,4).T)[:,[0,2]].reshape(4,4)


def train(seed, recorded, synthetic):
    nets = {k: make(k,seed) for k in KINDS}
    opt = {k:torch.optim.Adam(v.parameters(),lr=.01) for k,v in nets.items()}
    sched = {k:torch.optim.lr_scheduler.CosineAnnealingLR(o,STEPS,eta_min=.001) for k,o in opt.items()}
    rng = np.random.default_rng(seed+602)
    history = []
    for i in range(1,STEPS+1):
        m = 1 if i<=300 else int(rng.choice([1,2,3]))
        placement = int(rng.integers(10**8))
        raw = S.windows(recorded if i%2 else synthetic,16,16,rng)
        x, y = torch.from_numpy(raw), teacher(raw)[:,2:-1]
        f = (x @ field_matrix(m,placement))[:,2:-1].reshape(-1,4)
        loss_row = {}
        for k, net in nets.items():
            if k == "volume":
                cells = strips([n.part() for n in net],m,placement)
                pred = volume_seq(cells,x)[:,3:]
            else:
                pred = net(f).reshape_as(y)
            loss = (pred-y).square().mean()
            opt[k].zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.)
            opt[k].step()
            sched[k].step()
            loss_row[k] = round(loss.item(),7)
        if i==1 or i%200==0:
            print(seed,i,loss_row,flush=True)
            history.append([i,loss_row])
    torch.save({k:v.state_dict() for k,v in nets.items()},OUT/f"seed{seed}.pt")
    return history


if __name__ == "__main__":
    OUT.mkdir(exist_ok=False,parents=True)
    start = time.perf_counter()
    rec = np.concatenate([record(100+j*32,32,driver) for j,driver in enumerate(["hand","blend","rand"])])
    synth = S.synth(192,400,np.random.default_rng(1403))
    print("traces",rec.shape,"parameters",{k:sum(p.numel() for p in make(k,11).parameters()) for k in KINDS},flush=True)
    log = {}
    for seed in SEEDS:
        log[seed] = train(seed,rec,synth)
        (OUT/"training.json").write_text(json.dumps(log,indent=2))
        print("elapsed",round(time.perf_counter()-start,1),flush=True)
