"""Tabulate the designed-layout runs (layout.py) against the random-layout seam volumes (twistadd_inv_seam_half_s1-3).
  python layout_summary.py -> results/layout_summary.json (and a table on screen)
Per volume: exact (one half-turn seam) at 8..128 bits; kit (mean and lowest share 'as designed' over the 10 arrangements with marks);
split strength of the input gains |sum g r e^{i th}| / sum |g| r with a shuffle p (2,000 shuffles of the gains over the points), as LOG 11:21;
how far the points moved from their start (median); inner role: Spearman correlation of radius with |gain a - gain b| (negative = inner points
tell a from b more strongly, LOG 10:13)."""
import os, sys, json, glob
os.environ.setdefault('D', '1')
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2


def split(g, r, th, rng, n=2000):
    s = lambda gg: abs((gg * r * np.exp(1j * th)).sum()) / (np.abs(gg) * r).sum()
    v = s(g); null = np.array([s(rng.permutation(g)) for _ in range(n)]); return float(v), float((null >= v).mean()), float(np.degrees(np.angle((g * r * np.exp(1j * th)).sum())) % 360)


def rank(x): return np.argsort(np.argsort(x))
def spear(a, b): return float(np.corrcoef(rank(a), rank(b))[0, 1])


def describe(pt, start):
    sd = torch.load(pt, map_location='cpu')['state']; r, th, z = (torch.sigmoid(sd['r_raw']).numpy(), (sd['th'] % (2 * np.pi)).numpy(), torch.sigmoid(sd['z_raw']).numpy())
    ga, gb = sd['gin'][:, 0, 0].numpy(), sd['gin'][:, 0, 1].numpy(); rng = np.random.default_rng(0)
    P = lambda R, T, Z: np.stack([R * np.cos(T), R * np.sin(T), Z], 1); mv = np.linalg.norm(P(r, th, z) - P(*map(np.array, start)), axis=1)
    sa, sb = split(ga, r, th, rng), split(gb, r, th, rng)
    return dict(split_a=sa, split_b=sb, moved=float(np.median(mv)), inner=spear(r, np.abs(ga - gb)), r=r.round(3).tolist())


rows = []
for f in sorted(glob.glob(f'{HERE}/results/layout_*_s?.json')):
    d = json.load(open(f)); st = d['start']; k = [v['design'] for n, v in d['kit'].items() if not n.endswith('none') and v['design'] is not None]
    rows.append(dict(name=d['name'], layout=d['layout'], seed=d['seed'], exact={n: round(v, 3) for n, v in d['test'].items()}, kit_mean=float(np.mean(k)), kit_min=float(np.min(k)),
                     **describe(f'{HERE}/runs/{d["name"]}.pt', (st['r'], st['th'], st['z']))))
kj = json.load(open(f'{HERE}/results/kit.json'))
for s in (1, 2, 3):
    d = json.load(open(f'{HERE}/results/twistadd_inv_seam_half_s{s}.json')); v = W2.Vol(s).state_dict()
    k = [x['design'] for n, x in kj.items() if n.startswith(f'seam_half_s{s}_') and not n.endswith('swap') and not n.endswith('none') and x['design'] is not None]
    rows.append(dict(name=f'random layout (twistadd seam_half s{s})', layout=f'random{s}', seed=s, exact={n: round(d['test'][n]['exact'], 3) for n in d['test']}, kit_mean=float(np.mean(k)), kit_min=float(np.min(k)),
                     **describe(f'{HERE}/runs/twistadd_inv_seam_half_s{s}.pt', (torch.sigmoid(v['r_raw']).numpy(), (v['th'] % (2 * np.pi)).numpy(), torch.sigmoid(v['z_raw']).numpy()))))
json.dump(rows, open(f'{HERE}/results/layout_summary.json', 'w'), indent=1)
print(f"{'volume':42s} {'exact 8/16/32/64/128':28s} kit mean/min   split a (p)      split b (p)     moved  inner")
for w in rows:
    e = ' '.join(f"{w['exact'][n]:.2f}" for n in ('8', '16', '32', '64', '128'))
    print(f"{w['name']:42s} {e:28s} {w['kit_mean']:.2f}/{w['kit_min']:.2f}   {w['split_a'][0]:.2f} ({w['split_a'][1]:.3f})   {w['split_b'][0]:.2f} ({w['split_b'][1]:.3f})   {w['moved']:.2f}  {w['inner']:+.2f}")
