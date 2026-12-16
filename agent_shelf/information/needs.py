"""Isolated hive valuation school. Run with the dish Python. No LLM required."""
import argparse
import itertools
import json
from pathlib import Path
import subprocess
import torch
from torch import nn

HERE = Path(__file__).resolve().parent
PROFILES = torch.cat([.1 + .9*torch.eye(5), torch.tensor([[0., .1, .3, .1, .1]])])
NAMES = ['hunger','safety','energy','integrity','learning','fed']
torch.set_num_threads(1)


class Judge(nn.Module):
    """One token per matching consequence and urgency, shared across needs."""
    def __init__(self):
        super().__init__()
        self.model = nn.Sequential(nn.Linear(2, 16),
            nn.TransformerEncoderLayer(16, 2, 32, dropout=0, activation='gelu',
                                       batch_first=True, norm_first=True),
            nn.Linear(16, 1))

    def forward(self, d, u):
        return self.model(torch.stack([d,u], -1)).sum((1,2))


def school(seed, sparse):
    torch.manual_seed(seed)
    judge = Judge()
    rng = torch.Generator().manual_seed(seed+103)
    opt = torch.optim.AdamW(judge.parameters(), lr=.004)
    for _ in range(900):
        d = torch.rand(128,5)*2-1
        u = torch.rand_like(d)
        if sparse:
            d[:64] *= torch.rand((64,5),generator=rng) > .75
            u[:64].square_()
        loss = (judge(d,u) - (d*u).sum(1)).square().mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return judge.eval().requires_grad_(False)


def scores(model,d,u):
    return model(d[:,None].expand(-1,len(u),-1).flatten(0,1),
                 u.repeat(len(d),1)).view(len(d),len(u))


def assess(value, pred):
    valid = value.abs()>1e-6
    ok = (pred*value>0) & valid
    i,j = torch.combinations(torch.arange(value.size(1))).T
    opposite = (value[:,i]*value[:,j]<0) & valid[:,i] & valid[:,j]
    both = ok[:,i] & ok[:,j] & opposite
    return dict(correct=ok.sum(0).tolist(), count=valid.sum(0).tolist(),
                pairs=int(opposite.sum()), both=int(both.sum()),
                rows=int(opposite.any(1).sum()), hunger_safety=int(opposite[:,0].sum()),
                hs_both=int(both[:,0].sum()))


@torch.no_grad()
def probe(model,rows):
    d = torch.tensor([r['delta'] for r in rows], dtype=torch.float)
    u = PROFILES
    value = d @ u.T
    direct = scores(model,d,u)
    tests = dict(direct=direct, hidden=scores(model,d,u.mean(0,keepdim=True).expand_as(u)),
                 shuffled=scores(model,d,u.roll(1,0)), needs_only=scores(model,d*0,u),
                 meals=d[:,0:1].expand_as(value))
    for row,target,y in zip(rows,value,direct):
        row['value'] = target.tolist()
        row.setdefault('judges',[]).append(y.tolist())
    result = {k:assess(value,v) for k,v in tests.items()}
    # A two-by-two crossover per need pair, with the same signs at three ratios.
    a = torch.tensor([.04,.5,1.])
    checks = []
    for i,j in itertools.combinations(range(5),2):
        x = torch.zeros(3,5)
        x[:,i],x[:,j] = a,-a.flip(0)
        x = torch.cat([x,-x])
        profiles = u[[i,j]]
        y = scores(model,x,profiles)
        checks.append(((x@profiles.T)*y>0).tolist())
    good = torch.tensor(checks)
    result['four_corners'] = int(good[:,[1,4]].flatten(1).all(1).sum())
    result['full_sweep'] = int(good.flatten(1).all(1).sum())
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--sparse", action="store_true")
    sparse = parser.parse_args().sparse
    rows = json.loads(subprocess.check_output(['node',HERE/'needs.cjs']))
    results = {}
    for seed in [11,29,47]:
        model = school(seed,sparse)
        results[seed] = probe(model,rows)
        print(seed,results[seed]['direct'],results[seed]['shuffled']['both'],
              results[seed]['four_corners'],results[seed]['full_sweep'],flush=True)
    data = dict(names=NAMES,profiles=PROFILES.tolist(),results=results,rows=rows)
    (HERE/('needs_sparse.json' if sparse else 'needs.json')).write_text(json.dumps(data,indent=None),encoding='utf8')

