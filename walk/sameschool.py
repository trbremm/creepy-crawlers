"""Same-or-different school: delayed match-to-sample (owner chose "Same or different" as the next cognitive skill, LOG 2026-12-05).
The point is the lesson, not the task: does a COMPARISON generalise to things never seen when it is one rule shared along the item's channels with
a pooled verdict (the axis lesson), where a plain memory learns the items themselves?
  KIND=comp SEED=1 python sameschool.py     train (KIND comp | untied | gru)  -> runs/same_<kind>_<seed>.pt, results/same_<kind>_<seed>.json
Episode: a SAMPLE item is shown (cue flag), then D distractor items, then a PROBE (probe flag): answer "same as the sample?" (50/50).
Items: patterns over F = 16 channels (+-1), with fresh noise (sd 0.3) at every showing. Training items: a vocabulary of 50 in which channels 12-15 never
vary (always +1), and training near decoys never flip them; novel items: 50 others, all channels varying. Exam 'unpractised channels': near decoys
that differ ONLY in channels 12-15 (a shared rule should catch them; per-channel rules there never learned to compare).
  compraw  as comp, but the cell gets only [x, m, probe flag]: it must invent the comparison (no product or difference handed to it).
Traps against shortcuts: on half of the "different" trials the probe item also appeared among the distractors (so "seen recently" is not "same as
the sample"); control: the sample replaced by a random item at test (no information) must give ~50%.
Graded: near decoys (the sample with 2 of 16 channels flipped) appear from 40% of training on (half of the "different" trials).
Models (all see the same inputs: the item and the two flags):
  comp    every channel runs ONE shared rule: a memory m_c that stores the item on the cue (store strength learned), and a comparison of now with
          m_c ([x, m, x*m, |x - m|, probe flag] -> 8 tanh -> 1); the verdict pools the channels (mean), no per-channel read-out. ~70 numbers.
  untied  the same, with a separate rule and read-out weight per channel (control: does sharing matter?). ~16x the numbers.
  gru     a plain recurrent net (64 units) on the whole item and the flags.
Exams (2000 episodes each): trained items and delays (1-10); novel items; long delays (20, 40); near decoys (2 and 1 channel flipped); wider
items (24 channels; comp only, the others cannot take another width); the no-information control."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.environ.get
DEV = 'cuda' if torch.cuda.is_available() and not E('CPU') else 'cpu'
F, NV, NOISE, H = 16, 50, 0.3, 8


FIXED = list(range(12, 16))   # channels that never vary in the TRAINING items (always +1) and are never flipped by training near decoys


def vocab(seed, n=NV, f=F, fixed=False):
    g = torch.Generator().manual_seed(seed); V = (torch.randint(0, 2, (n, f), generator=g) * 2 - 1).float()
    if fixed: V[:, FIXED] = 1.0
    return V


def episodes(V, B, dmin, dmax, near=0.0, nflip=2, ctrl=False, f=None, flip_in=None):
    """-> X (B, T, f), flags (B, T, 2), y (B,). The sample sits D+1 steps before the probe (last step)."""
    f = f or V.shape[1]; T = dmax + 2; D = torch.randint(dmin, dmax + 1, (B,)); same = torch.rand(B) < 0.5
    idx = torch.randint(0, len(V), (B, T)); X = V[idx].clone(); s_pos = T - 2 - D; ar = torch.arange(B)
    samp = X[ar, s_pos].clone(); probe = samp.clone()
    diff = ~same; other = V[torch.randint(0, len(V), (B,))]
    nearm = diff & (torch.rand(B) < near)
    allowed = torch.zeros(f); allowed[flip_in if flip_in is not None else list(range(f))] = 1.0
    flip = torch.zeros(B, f); fi = (torch.rand(B, f) + (1 - allowed) * 2).argsort(1)[:, :nflip]; flip.scatter_(1, fi, 1.0)   # flip only allowed channels
    probe = torch.where(diff[:, None], torch.where(nearm[:, None], samp * (1 - 2 * flip), other), probe)
    probe = torch.where((diff & ~nearm & (other == samp).all(1))[:, None], -samp, probe)   # a random "other" that happens to equal the sample
    X[:, -1] = probe
    rep = diff & (torch.rand(B) < 0.5) & (D > 0)                                           # the probe item also appears among the distractors
    if rep.any():
        pos = s_pos + 1 + (torch.rand(B) * D.clamp(min=1).float()).long().clamp(max=T - 2); X[ar[rep], pos[rep]] = probe[rep]
    if ctrl: X[ar, s_pos] = V[torch.randint(0, len(V), (B,))]
    X = X + NOISE * torch.randn_like(X); fl = torch.zeros(B, T, 2); fl[ar, s_pos, 0] = 1; fl[:, -1, 1] = 1
    mask = torch.arange(T)[None] >= s_pos[:, None]; X = X * mask[:, :, None]                 # nothing before the sample
    return X.to(DEV), fl.to(DEV), same.float().to(DEV)


class Comp(nn.Module):
    def __init__(s, tied=True, f=F, raw=False):
        super().__init__(); G = 1 if tied else f; s.tied = tied; s.raw = raw   # raw: the cell gets only [x, m, probe flag]; it must invent the comparison
        s.W1 = nn.Parameter(torch.randn(G, 5, H) * 0.5); s.b1 = nn.Parameter(torch.zeros(G, H)); s.W2 = nn.Parameter(torch.randn(G, H) * 0.3)
        s.gs = nn.Parameter(torch.tensor([0.0, 2.0])); s.lk = nn.Parameter(torch.tensor(-6.0)); s.w = nn.Parameter(torch.ones(G)); s.b = nn.Parameter(torch.tensor(0.0))
    def forward(s, X, fl):
        B, T, f = X.shape; m = torch.zeros(B, f, device=X.device)
        for t in range(T):
            g = torch.sigmoid(s.gs[1] * fl[:, t, :1] * 4 - 4 + s.gs[0])   # store strength: high on the cue, low otherwise (both learned)
            m = (1 - torch.sigmoid(s.lk)) * ((1 - g) * m + g * X[:, t])
        x = X[:, -1]; z = 0.0 if s.raw else 1.0; feat = torch.stack([x, m, z * x * m, z * (x - m).abs(), fl[:, -1, 1:2].expand(B, f)], 2)   # B, f, 5
        if s.tied: d = torch.tanh(feat @ s.W1[0] + s.b1[0]) @ s.W2[0]; return (d * s.w[0]).mean(1) * 4 + s.b
        d = (torch.tanh(torch.einsum('bfi,fih->bfh', feat, s.W1) + s.b1) * s.W2).sum(2); return (d * s.w).mean(1) * 4 + s.b


class GRU(nn.Module):
    def __init__(s): super().__init__(); s.g = nn.GRU(F + 2, 64, batch_first=True); s.o = nn.Linear(64, 1)
    def forward(s, X, fl): return s.o(s.g(torch.cat([X, fl], 2))[0][:, -1])[:, 0]


def make(kind): return Comp(True) if kind == 'comp' else Comp(True, raw=True) if kind == 'compraw' else Comp(False) if kind == 'untied' else GRU()


def acc(m, V, n=2000, **kw):
    with torch.no_grad(): X, fl, y = episodes(V, n, **kw); return float(((m(X, fl) > 0).float() == y).float().mean())


def main():
    kind, seed, steps = E('KIND', 'comp'), int(E('SEED', '1')), int(E('STEPS', '3000')); name = f'same_{kind}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    torch.manual_seed(seed); Vtr, Vnew = vocab(1000, fixed=True), vocab(2000); TRF = [c for c in range(F) if c not in FIXED]; m = make(kind).to(DEV); n = sum(p.numel() for p in m.parameters())
    opt = torch.optim.Adam(m.parameters(), lr=3e-3); t0 = time.time(); hist = []
    print(json.dumps(dict(kind=kind, seed=seed, steps=steps, nparams=n, device=DEV)), flush=True)
    for it in range(steps + 1):
        near = 0.5 if it >= 0.4 * steps else 0.0
        if it % 500 == 0:
            ev = dict(step=it, trained=acc(m, Vtr, dmin=1, dmax=10, near=near, flip_in=TRF), novel=acc(m, Vnew, dmin=1, dmax=10, near=near)); hist.append(ev)
            print(f"step {it:5d}  trained items {ev['trained']:.0%}  novel items {ev['novel']:.0%}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        X, fl, y = episodes(Vtr, 256, 1, 10, near=near, flip_in=TRF); loss = nn.functional.binary_cross_entropy_with_logits(m(X, fl), y)
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind), f'{HERE}/runs/{name}.pt')
    ex = dict(trained=acc(m, Vtr, dmin=1, dmax=10, near=0.5, flip_in=TRF), near_2_in_unpractised_channels=acc(m, Vnew, dmin=1, dmax=10, near=1.0, nflip=2, flip_in=FIXED),
              near_1_in_unpractised_channel=acc(m, Vnew, dmin=1, dmax=10, near=1.0, nflip=1, flip_in=FIXED), novel_items=acc(m, Vnew, dmin=1, dmax=10, near=0.5),
              delay_20=acc(m, Vtr, dmin=20, dmax=20, near=0.5), delay_40=acc(m, Vtr, dmin=40, dmax=40, near=0.5),
              novel_items_delay_40=acc(m, Vnew, dmin=40, dmax=40, near=0.5),
              near_2_channels=acc(m, Vnew, dmin=1, dmax=10, near=1.0, nflip=2), near_1_channel=acc(m, Vnew, dmin=1, dmax=10, near=1.0, nflip=1),
              no_information_control=acc(m, Vtr, dmin=1, dmax=10, near=0.5, ctrl=True))
    if kind in ('comp', 'compraw'): ex['wider_items_24ch'] = acc(m, vocab(3000, f=24), dmin=1, dmax=10, near=0.5)
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps, nparams=n), history=hist, test=ex, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '  '.join(f'{k} {v:.0%}' for k, v in ex.items()) + f'  ({n} numbers)', flush=True)


if __name__ == '__main__':
    main()
