"""Wiring school: one evaluation for every trained rule on the same streams (REVIEW 2026-12-06 10:50, item 4).
  python wire_eval.py [TAG]  -> results/wire_eval<TAG>.json
Adds to wireschool.test:
  - the reachable ceiling: an observer that knows only the MIX of rates (never / 0.002 / 0.02, a third each) and infers each link's own
    rate from that link's history (it keeps, per link, how likely each rate is and what each rate would believe now);
  - surprise per stream, so differences come with a standard error over the 48 streams (paired: every rule sees the same streams);
  - the repetition probe: one link crossed once, or crossed 5 times 10 steps apart, then left alone: steps until its belief "open"
    falls below 75% (cap 3000)."""
import os, sys, json, glob
import numpy as np, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wireschool as Wr
from wireschool import DEV, sym, world
from routeschool import DX
MIX = torch.tensor([0.0, 0.002, 0.02])


def streams(rules, seed, n, B, T, regime):
    """every rule on the same B streams -> {name: per-stream surprise [B]} incl. references"""
    rng = np.random.default_rng(seed); L, Q, g = world(rng, n, B, regime); pos = torch.randint(0, n, (B, 2), generator=g).to(DEV); head = torch.randint(0, 4, (B,), generator=g).to(DEV); ar = torch.arange(B, device=DEV)
    Ws = {k: torch.zeros(B, 4, n, n, r.S, device=DEV) for k, r in rules.items()}; tried = torch.zeros(B, 4, n, n, dtype=torch.bool, device=DEV); dxy = torch.tensor(DX, device=DEV)
    latch = torch.full((B, 4, n, n), 0.5, device=DEV); ideal = latch.clone(); fade = latch.clone(); Q4 = sym(Q[:, 0], Q[:, 1]); mix = MIX.to(DEV)
    pj = torch.full((B, 4, n, n, 3), 0.5, device=DEV); wj = torch.full((B, 4, n, n, 3), 1 / 3, device=DEV)                # mixture observer: belief under each rate, weight of each rate
    tot = {k: torch.zeros(B, device=DEV) for k in list(rules) + ['latch', 'fade', 'ideal', 'mixture']}; cnt = torch.zeros(B, device=DEV)
    edge0 = torch.ones(n, n, device=DEV); edge0[-1] = 0; edge2 = torch.ones(n, n, device=DEV); edge2[:, -1] = 0
    for t in range(T):
        f0 = (torch.rand(B, n, n, generator=g).to(DEV) < Q[:, 0]) & (edge0 > 0); f2 = (torch.rand(B, n, n, generator=g).to(DEV) < Q[:, 1]) & (edge2 > 0)
        L = sym(torch.where(f0, 1 - L[:, 0], L[:, 0]), torch.where(f2, 1 - L[:, 2], L[:, 2]))
        turn = torch.rand(B, generator=g).to(DEV) > 0.7; head = torch.where(turn, torch.randint(0, 4, (B,), generator=g).to(DEV), head)
        nxt = pos + dxy[head]; inside = ((nxt >= 0) & (nxt < n)).all(1); go = inside & (L[ar, head, pos[:, 0], pos[:, 1]] > 0)
        ev = torch.zeros(B, 4, n, n, dtype=torch.long, device=DEV); ev[ar, head, pos[:, 0], pos[:, 1]] = torch.where(go, 1, 3)
        nc = nxt.clamp(0, n - 1); back = head ^ 1; ev[ar[inside], back[inside], nc[inside, 0], nc[inside, 1]] = torch.where(go[inside], 2, 4)
        pos = torch.where(go[:, None], nxt, pos); head = torch.where(go, head, torch.randint(0, 4, (B,), generator=g).to(DEV))
        tried = tried | (ev > 0); m = tried.float(); cnt += m.sum((1, 2, 3)); opened, shut = (ev == 1) | (ev == 2), (ev == 3) | (ev == 4)
        ideal = ideal * (1 - Q4) + (1 - ideal) * Q4; fade = fade * (1 - 0.004) + (1 - fade) * 0.004; pj = pj * (1 - mix) + (1 - pj) * mix
        seen = opened | shut; lik = torch.where(opened[..., None], pj, 1 - pj).clamp(1e-6); wn = wj * lik; wn = wn / wn.sum(-1, keepdim=True); wj = torch.where(seen[..., None], wn, wj)
        pj = torch.where(opened[..., None], torch.ones_like(pj), torch.where(shut[..., None], torch.zeros_like(pj), pj))
        for b_, hi, lo in ((latch, 0.98, 0.02), (ideal, 0.999, 0.001), (fade, 0.999, 0.001)): b_[opened] = hi; b_[shut] = lo
        bel = dict(latch=latch, fade=fade, ideal=ideal, mixture=(wj * pj).sum(-1))
        for k, r in rules.items(): Ws[k] = r.step(Ws[k], ev); bel[k] = torch.sigmoid(r.read(Ws[k])[..., 0])
        for k, p in bel.items(): tot[k] += (F.binary_cross_entropy(p.clamp(1e-3, 1 - 1e-3), L, reduction='none') * m).sum((1, 2, 3))
    return {k: (v / cnt).cpu().numpy() for k, v in tot.items()}


def probe(rule):
    out = {}
    for name, times in (('once', (0,)), ('five', (0, 10, 20, 30, 40))):
        W = torch.zeros(1, rule.S, device=DEV); last = max(times); left = None
        for t in range(last + 3001):
            W = rule.step(W, torch.tensor([1 if t in times else 0], device=DEV)); p = float(torch.sigmoid(rule.read(W))[0, 0])
            if t == last: p0 = p
            if t > last and p < 0.75: left = t - last; break
        out[name] = dict(belief_after=p0, steps_above_75=left if left is not None else 3000)
    return out


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else ''; rules = {}
    for f in sorted(glob.glob(f'{HERE}/runs/wire_*_[123]{tag}.pt')):
        name = os.path.basename(f)[5:-3]; ck = torch.load(f, map_location=DEV); r = Wr.Rule(ck['kind']).to(DEV); r.load_state_dict(ck['state']); rules[name] = r
    out = dict(streams={}, probe={})
    with torch.no_grad():
        for n in (8, 16):
            for reg in ('calm', 'volatile', 'mixed'):
                r = streams(rules, 9000 + n, n, 48, 400, reg); out['streams'][f'n{n}_{reg}'] = {k: v.tolist() for k, v in r.items()}
                print(f"{n:2d} x {n:<2d} {reg:8s} " + '  '.join(f"{k} {v.mean():.3f}" for k, v in r.items()), flush=True)
        for k, r in rules.items(): out['probe'][k] = probe(r); print('probe', k, out['probe'][k], flush=True)
    json.dump(out, open(f'{HERE}/results/wire_eval{tag}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
