"""Train fresh seeds 4-12 with the unchanged school; test density like check.py on fresh placements."""
import sys, json, itertools
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]/'rhythm_school'))
from train import t, train, field, placement
out = {}
seed = int(sys.argv[1])
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'weights'
p = train(seed)
json.dump({k: v.tolist() for k, v in p.items()}, open(OUT / f'rhythm_s{seed}.json', 'w'))
t.manual_seed(1000 + seed)  # fresh exam, not check.py's 71923
bits = t.tensor(list(itertools.product([0,1],repeat=3))).repeat(128,1)
u = t.rand(*bits.shape)
x = t.where(bits.bool(), 1.13+.45*u, .48+.35*u)
want = bits.diff().abs().all(1)
res = {}
for n in [4,8,16,24]:  # 1/2x, 1x, 2x, 3x of 8
    tot = [0,0,0]
    for j in range(12):
        off = placement(n)
        pair, seq = field(p,x,t.where(want,1.58,0.),off)
        ok = t.where(want,seq.sigmoid()>=.8,seq.sigmoid()<=.2)
        _, tail = field(p,x,t.full_like(x[:,0],3.2),off)
        good = t.where(t.nn.functional.one_hot(bits,2).bool(),pair.sigmoid()>=.8,pair.sigmoid()<=.2).all((1,2))
        for i,v in enumerate([int((~ok).sum()),int((tail.sigmoid()>.2).sum()),int((~good).sum())]): tot[i]+=v
    res[n] = tot
print(seed, json.dumps(res), {k: [round(a,3) for a in (v.tolist() if v.dim() else [v.item()])] for k,v in p.items() if k in ('ear','width')}, flush=True)
