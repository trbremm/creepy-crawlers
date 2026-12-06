"""Wiring school: replace the hand rule "walking from one cell to the next links them; a bump blocks the link" (mazemem.py) by one learned
rule on every link (school 2 of the plan agreed 2026-12-06).   KIND=one SEED=1 python wireschool.py -> runs/wire_<kind>_<seed>.pt, results/...json
World: an N x N sheet of cells with links (a random maze, as in routeschool.py). Doors change: every step each link flips open <-> shut
with its own small chance q. A walker wanders (keeps its heading 70% of the time). Each step ONE link gets evidence: the walker crossed
it (seen from this side or from the other side) or bumped into it (from this side or the other). All other links get nothing.
Rule: every link keeps S numbers. Each step: state <- keep x state + f(state, what happened to me this step), the same f on every link.
A read-out (shared) turns the state into a belief "I am open". Borrowed from the mushroom-body rule: one small rule on every synapse,
trained live on streams, memory fading between lessons at a learned speed.
  KIND=one    S = 2, one learned forgetting speed
  KIND=multi  S = 4, each number its own forgetting speed (started spread from 0.1% to 30% per step): chambers
  KIND=funnel S = 4 as a funnel (owner, 2026-12-06: "What about a funnel instead of an hourglass?"): evidence is written into the top
              chamber; from each chamber some runs DOWN only, through a neck that lets only so much through per step (tanh), so a single
              event mostly drains away at the top while repeated evidence gets through; every chamber leaks away at its own learned rate
              (started fast at the top, 10% per step, to slow at the bottom, 0.2%).
  KIND=flow   S = 4 as an hourglass (owner, 2026-12-06: "the layers should leak into each other like the hour glass concept"): evidence is
              written into the top chamber only; each chamber leaks into its neighbour (both ways, towards the emptier one) at a learned
              rate, a learned share of what leaves arrives (deeper chambers can be 'bigger', so slower); only the bottom chamber leaks away.
Regimes: calm (q = 0.0005 per step), volatile (q = 0.01), mixed (each link its own q: never, 0.002 or 0.02, a third each). Training mixes all.
Score, at every step, over links that have had evidence at least once: 'surprise' (cross-entropy of the belief against the truth, lower =
better calibrated) and 'right' (belief on the right side of 50%). Because doors flip both ways equally, the best GUESS is always the last
thing seen, so 'right' cannot tell a good memory from a hand latch; 'surprise' can (how sure to stay as evidence ages).
References on the same streams: hand latch (crossed -> 1, bump -> 0, kept for ever; scored as 0.98 / 0.02 so its surprise is finite);
one-speed fade (the latch fading towards 50% at the best single speed for the regime mix); ideal (told every link's own q)."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import routeschool as R
from routeschool import shift, DEV, DX
E = os.environ.get
QS = dict(calm=0.0005, volatile=0.01)


def world(rng, n, B, regime):
    L = torch.tensor(np.stack([R.maze(rng, n)[0] for _ in range(B)])).to(DEV); g = torch.Generator(device='cpu').manual_seed(int(rng.integers(1 << 30)))
    def rates(r):
        if r == 'mixed': return torch.tensor([0.0, 0.002, 0.02])[torch.randint(0, 3, (2, n, n), generator=g)]
        return torch.full((2, n, n), QS[r])
    regs = [regime if regime != 'all' else ('calm', 'volatile', 'mixed')[int(rng.integers(3))] for _ in range(B)]
    Q = torch.stack([rates(r) for r in regs]).to(DEV)                                              # [B, 2, n, n]: flip chance of the link to +x and to +y
    return L, Q, g


def sym(L0, L2):
    """the four sides from the two 'forward' ones (a link is one thing seen from both ends)"""
    return torch.stack([L0, shift(L0[:, None], 1)[:, 0], L2, shift(L2[:, None], 3)[:, 0]], 1)


class Rule(nn.Module):
    def __init__(s, kind):
        super().__init__(); s.kind = kind; s.S = 2 if kind == 'one' else 4; s.net = nn.Sequential(nn.Linear(s.S + 5, 12), nn.Tanh(), nn.Linear(12, 1 if kind in ('flow', 'funnel') else s.S)); s.read = nn.Linear(s.S, 1)
        lg = lambda v: torch.log(torch.tensor(v) / (1 - torch.tensor(v)))
        if kind == 'flow':                                                                         # hourglass: evidence enters the top chamber only; chambers leak into each other; the bottom one leaks away
            s.g = nn.Parameter(lg([0.2, 0.05, 0.012])); s.a = nn.Parameter(lg([0.5, 0.5, 0.5])); s.decay = nn.Parameter(lg([0.002]))
        elif kind == 'funnel':                                                                     # funnel: wide and fast at the top, narrow and slow below; one way down through a neck; every chamber leaks away
            s.g = nn.Parameter(lg([0.1, 0.03, 0.01])); s.decay = nn.Parameter(lg([0.1, 0.03, 0.008, 0.002]))
        else: s.decay = nn.Parameter(lg([0.02] if kind == 'one' else [0.001, 0.007, 0.05, 0.3]))

    def forget(s):                                                                                 # share lost per step (flow: 3 flow rates between chambers, 3 shares that arrive, the bottom leak)
        if s.kind == 'funnel': return torch.cat([torch.sigmoid(s.g), torch.sigmoid(s.decay)])
        return torch.cat([torch.sigmoid(s.g), torch.sigmoid(s.a), torch.sigmoid(s.decay)]) if s.kind == 'flow' else torch.sigmoid(s.decay)

    def step(s, W, ev):
        if s.kind == 'flow':
            x = list(W.unbind(-1)); x[0] = x[0] + s.net(torch.cat([W, F.one_hot(ev, 5).float()], -1))[..., 0]; g, a = torch.sigmoid(s.g), torch.sigmoid(s.a)
            for i in range(1, 4): flux = g[i - 1] * (x[i - 1] - x[i]); x[i - 1] = x[i - 1] - flux; x[i] = x[i] + a[i - 1] * flux      # sand runs towards the emptier neighbour, both ways
            x[3] = (1 - torch.sigmoid(s.decay)[0]) * x[3]; return torch.stack(x, -1)
        if s.kind == 'funnel':
            x = list(W.unbind(-1)); x[0] = x[0] + s.net(torch.cat([W, F.one_hot(ev, 5).float()], -1))[..., 0]; g, lk = torch.sigmoid(s.g), torch.sigmoid(s.decay)
            for i in range(1, 4): through = torch.tanh(g[i - 1] * x[i - 1]); x[i - 1] = x[i - 1] - through; x[i] = x[i] + through                # only so much fits through the neck per step
            return torch.stack([(1 - lk[i]) * x[i] for i in range(4)], -1)
        keep = 1 - s.forget(); keep = keep.expand(s.S) if keep.numel() == 1 else keep
        return keep * W + s.net(torch.cat([W, F.one_hot(ev, 5).float()], -1))


def stream(rule, rng, n, B, T, regime, train=False):
    """-> loss (mean surprise of the rule) and, per reference, surprise and right, all over links that have had evidence"""
    L, Q, g = world(rng, n, B, regime); pos = torch.randint(0, n, (B, 2), generator=g).to(DEV); head = torch.randint(0, 4, (B,), generator=g).to(DEV); ar = torch.arange(B, device=DEV)
    W = torch.zeros(B, 4, n, n, rule.S, device=DEV); tried = torch.zeros(B, 4, n, n, dtype=torch.bool, device=DEV); dxy = torch.tensor(DX, device=DEV)
    latch = torch.full((B, 4, n, n), 0.5, device=DEV); ideal = latch.clone(); fade = latch.clone(); Q4 = sym(Q[:, 0], Q[:, 1]); qbar = float(E('QBAR', '0.004'))
    tot = {k: 0.0 for k in ('rule', 'latch', 'fade', 'ideal')}; rgt = dict(tot); cnt = 0.0; loss = 0.0; edge0 = torch.ones(n, n, device=DEV); edge0[-1] = 0; edge2 = torch.ones(n, n, device=DEV); edge2[:, -1] = 0
    for t in range(T):
        f0 = (torch.rand(B, n, n, generator=g).to(DEV) < Q[:, 0]) & (edge0 > 0); f2 = (torch.rand(B, n, n, generator=g).to(DEV) < Q[:, 1]) & (edge2 > 0)        # doors flip
        L = sym(torch.where(f0, 1 - L[:, 0], L[:, 0]), torch.where(f2, 1 - L[:, 2], L[:, 2]))
        turn = torch.rand(B, generator=g).to(DEV) > 0.7; head = torch.where(turn, torch.randint(0, 4, (B,), generator=g).to(DEV), head)
        nxt = pos + dxy[head]; inside = ((nxt >= 0) & (nxt < n)).all(1); go = inside & (L[ar, head, pos[:, 0], pos[:, 1]] > 0)
        ev = torch.zeros(B, 4, n, n, dtype=torch.long, device=DEV); ev[ar, head, pos[:, 0], pos[:, 1]] = torch.where(go, 1, 3)                                     # 1 crossed (this side), 3 bumped (this side)
        nc = nxt.clamp(0, n - 1); back = head ^ 1; ev[ar[inside], back[inside], nc[inside, 0], nc[inside, 1]] = torch.where(go[inside], 2, 4)                       # 2 crossed / 4 bumped, seen from the other side
        pos = torch.where(go[:, None], nxt, pos); head = torch.where(go, head, torch.randint(0, 4, (B,), generator=g).to(DEV))
        W = rule.step(W, ev); tried = tried | (ev > 0); m = tried.float(); cnt += float(m.sum())
        opened, shut = (ev == 1) | (ev == 2), (ev == 3) | (ev == 4)
        ideal = ideal * (1 - Q4) + (1 - ideal) * Q4; fade = fade * (1 - qbar) + (1 - fade) * qbar
        for b_, hi, lo in ((latch, 0.98, 0.02), (ideal, 0.999, 0.001), (fade, 0.999, 0.001)): b_[opened] = hi; b_[shut] = lo
        logit = rule.read(W)[..., 0]; ce = F.binary_cross_entropy_with_logits(logit, L, reduction='none'); loss = loss + (ce * m).sum() / m.sum().clamp(min=1)
        with torch.no_grad():
            for k, p in (('rule', torch.sigmoid(logit)), ('latch', latch), ('fade', fade), ('ideal', ideal)):
                tot[k] += float((F.binary_cross_entropy(p.clamp(1e-4, 1 - 1e-4), L, reduction='none') * m).sum()); rgt[k] += float((((p > 0.5).float() == L).float() * m).sum())
        if not train: W = W.detach()
    return loss / T, {k: dict(surprise=tot[k] / cnt, right=rgt[k] / cnt) for k in tot}


def test(rule, seed=4242):
    out = {}
    with torch.no_grad():
        for n in (8, 16):
            for reg in ('calm', 'volatile', 'mixed'):
                out[f'n{n}_{reg}'] = stream(rule, np.random.default_rng(seed + n), n, 48, 400, reg)[1]
    return out


def main():
    kind, seed, steps = E('KIND', 'one'), int(E('SEED', '1')), int(E('STEPS', '1500')); torch.manual_seed(seed); rng = np.random.default_rng(seed); rule = Rule(kind).to(DEV); opt = torch.optim.Adam(rule.parameters(), 3e-3)
    npar = sum(p.numel() for p in rule.parameters()); name = f'wire_{kind}_{seed}' + E('TAG', ''); t0 = time.time(); hist = []
    for it in range(steps + 1):
        if it % 500 == 0 or it == steps:
            r = test(rule); hist.append(dict(step=it, forget=rule.forget().tolist(), **{k: v['rule'] for k, v in r.items()}))
            print(f"step {it:5d}  " + '  '.join(f"{k} {v['rule']['surprise']:.3f} (ideal {v['ideal']['surprise']:.3f})" for k, v in r.items()) + f"  forget {np.round(rule.forget().tolist(), 4).tolist()}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        loss, _ = stream(rule, rng, 8, int(E('BB', '24')), int(E('TT', '150')), 'all', train=True); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(rule.parameters(), 1.0); opt.step()
    r = test(rule); torch.save(dict(state=rule.state_dict(), kind=kind), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps, nparams=npar), history=hist, test=r, forget=rule.forget().tolist(), seconds=time.time() - t0), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name} ({npar} numbers), surprise rule / latch / one-speed fade / ideal; right rule / latch:  " + '  '.join(f"{k}: {v['rule']['surprise']:.3f} / {v['latch']['surprise']:.3f} / {v['fade']['surprise']:.3f} / {v['ideal']['surprise']:.3f}; {v['rule']['right']:.1%} / {v['latch']['right']:.1%}" for k, v in r.items()), flush=True)


if __name__ == '__main__':
    main()
