"""Small-world shortcuts in the orientation-school sheet (cog_smallworld, 2026-12-05).

Question: the shuffled sheet (V6) beat the ordered time x order sheet (V4). Is that because shuffling shortens the
paths from the input cells to the read-out cell? Test: keep V4's local lattice and add a few long-range links.

Every lobe here is V4's sheet (18 time x 3 order cells, 2 canals at 0 and 90 deg, one shared residual rule,
20 settles) plus ONE extra neighbour slot, the "shortcut" slot, so the rule knows which input is a shortcut:
  S0     shortcut slot always empty (same weights as S*, no shortcuts): the matched baseline
  S1     1% of the lattice's 174 directed links added as shortcuts (2 links)
  S5     5%  (9 links)
  S20    20% (35 links)
  S20loc control: 35 extra links, but LOCAL (source within 2 lattice steps, diagonal/skip-one) -> same added
         wiring, no long range
  NEAR   control without shortcuts: ordered sheet, shortcut slot empty, read-out moved to cell (t=4, order=1), the
         middle of the input block one layer up. Its input->read-out distances (mean 3.0, max 5) match the shuffled
         sheet's (mean 3.1-3.75, max 5-6).
A shortcut is a directed link: a random target cell reads a random source cell (not itself, not already a lattice
neighbour). Each target gets at most one. Wiring is drawn from the run's seed, so the 3 seeds are 3 wirings.

Usage: python smallworld.py LOBE SEED [--steps 3000]   (RULE_INIT=1.0 as in the orientation school's final runs)
Also: python smallworld.py stats   -> input->read-out path lengths for every lobe and seed (no training).
"""
import json, math, sys, time, argparse, os
from collections import deque
import numpy as np
import torch, torch.nn as nn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cog_orient")); sys.path.insert(0, HERE)
os.environ.setdefault("RULE_INIT", "1.0")
import orient as O
from orient import W, NF, SCALE

T, OR = W + NF, 3
NLINKS = 174           # directed lattice links of the 18x3 sheet: time 2*17*3 + order 2*18*2
FRAC = {"S0": 0, "S1": 0.01, "S5": 0.05, "S20": 0.20, "S20loc": 0.20, "NEAR": 0,
        "NEARS1": 0.01, "R40": 0}   # topology test 2026-12-06: NEAR read-out + 2 random long links; ordered sheet with 40 settles

def cid(t, o): return t * OR + o

def geometry(lobe, rng):
    geo = O.geometry("sheet", rng)
    N = geo["N"]; sc = np.full(N, N)
    lattice = {c: set() for c in range(N)}
    for ax in geo["axes"]:
        for a in ax:
            for c in range(N):
                if a[c] < N: lattice[c].add(int(a[c]))
    k = int(round(FRAC[lobe] * NLINKS))
    targets = rng.choice(N, k, replace=False)
    for c in targets:
        if lobe == "S20loc":
            t, o = divmod(int(c), OR)
            cand = [cid(t + dt, o + do) for dt in range(-2, 3) for do in range(-2, 3)
                    if 0 <= t + dt < T and 0 <= o + do < OR and (dt, do) != (0, 0)]
        else:
            cand = list(range(N))
        cand = [s for s in cand if s != c and s not in lattice[int(c)]]
        sc[c] = rng.choice(cand)
    geo["sc"] = sc
    if lobe in ("NEAR", "NEARS1"): geo["out"] = cid(4, 1)
    return geo

def path_lengths(geo):
    N = geo["N"]; slots = [a[j] for a in geo["axes"] for j in (0, 1)] + [geo["sc"]]
    succ = [[] for _ in range(N)]
    for s in slots:
        for c in range(N):
            if s[c] < N: succ[s[c]].append(c)
    out = []
    for i in geo["inp"]:
        d = np.full(N, 999); d[i] = 0; q = deque([i])
        while q:
            u = q.popleft()
            for v in succ[u]:
                if d[v] > d[u] + 1: d[v] = d[u] + 1; q.append(v)
        out.append(int(d[geo["out"]]))
    return out

class SWVolume(O.Volume):
    def __init__(self, geo, canals, C=16, R=20):
        super().__init__(geo, canals, C=C, R=R)
        n_slots = 2 * len(geo["axes"]) + 1
        rule = O.Rule(C, 1, len(geo["axes"]))
        rule.f[0] = nn.Linear(C + 1 + 1 + n_slots * C, rule.f[0].out_features)
        self.rules = nn.ModuleList([rule])
        self.nbr = self.nbr + [torch.tensor(np.concatenate([geo["sc"], [geo["N"]]]))]

def build(lobe, rng):
    if lobe in ("V4", "V6"): return O.build(lobe, rng), None
    geo = geometry(lobe, rng)
    return SWVolume(geo, [0, 90], R=40 if lobe == "R40" else 20), geo

def stats():
    rows = {}
    for lobe in FRAC:
        for seed in range(3):
            geo = geometry(lobe, np.random.default_rng(seed))
            d = path_lengths(geo); rows[f"{lobe}_s{seed}"] = d
            print(f"{lobe:7s} s{seed} links={int((geo['sc'] < geo['N']).sum()):2d} dist={d} mean={np.mean(d):.2f} max={max(d)}")
    for seed in range(3):
        g = O.geometry("sheet_shuf", np.random.default_rng(seed)); g["sc"] = np.full(g["N"], g["N"])
        d = path_lengths(g); print(f"V6      s{seed} dist={d} mean={np.mean(d):.2f} max={max(d)}")
    return rows

def main():
    if sys.argv[1] == "stats": stats(); return
    ap = argparse.ArgumentParser(); ap.add_argument("lobe"); ap.add_argument("seed", type=int)
    ap.add_argument("--steps", type=int, default=3000); ap.add_argument("--batch", type=int, default=128); ap.add_argument("--lr", type=float, default=3e-3)
    a = ap.parse_args()
    torch.set_num_threads(1); torch.manual_seed(a.seed); rng = np.random.default_rng(a.seed)
    t0 = time.time(); curve = []
    model, geo = build(a.lobe, rng)
    opt = torch.optim.Adam(model.parameters(), a.lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, a.steps)
    for step in range(a.steps):
        obs, true = O.episodes(a.batch // 8 + 1, 40, rng)
        rel, newest, tgt = O.windows(obs, true, 40)
        pick = rng.choice(len(rel), a.batch, replace=False)
        pred = model(torch.tensor(rel[pick]) * SCALE)
        loss = ((pred - torch.tensor(tgt[pick] - newest[pick]) * SCALE) ** 2).mean()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
        if step % 100 == 0 or step == a.steps - 1:
            loss = loss.item(); curve.append((step, loss)); print(a.lobe, a.seed, step, f"{loss:.5f}", flush=True)
    model.eval()
    res = dict(init=O.INIT, lr=a.lr, lobe=a.lobe, seed=a.seed, steps=a.steps, params=sum(p.numel() for p in model.parameters()),
               secs=round(time.time() - t0), curve=curve, err=O.evaluate(a.lobe, model, a.seed))
    if geo is not None:
        res.update(shortcuts=int((geo["sc"] < geo["N"]).sum()), dist=path_lengths(geo), out=int(geo["out"]))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, "results", f"{a.lobe}_s{a.seed}.json"), "w"), indent=1)
    print(json.dumps(res["err"]))

if __name__ == "__main__":
    main()
