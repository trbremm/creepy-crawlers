"""Habituation taught by CONSEQUENCES, not by a hand-written curve (owner 12-09 16:42: "how could we replace the handwritten part?", 16:55 "yes").

neurons/habit_school.py taught the link rule with a teacher curve (startle exp(-n/2), count fading over 50 ticks). Here no curve is given.
The world has two hidden kinds of touch source, and the price of each mistake is the only teacher:
  TWIGS (harmless): a twig sits at one place (random angle, random kind) for D ticks, D ~ exponential with mean TWIG, touching now and then.
  PREDATORS: each arrives at a fresh place and touches ONCE; if the bug does not startle it is bitten.
Touches come one per slot (PON on-ticks + a 3-10 tick gap); in a slot a predator touches with probability PP, else one live twig (if any).
Sometimes a quiet spell of 20-60 ticks (time passes, twigs keep ageing). 1-2 twigs alive at a time (a dead twig is replaced by a new one).

Cost per touch with startle r (the read-out bump height, as in habit_school): CB * danger * (1 - r)^2 + CS * (1 - danger) * r^2.
A proper scoring rule: the best r is CB p / (CB p + CS (1 - p)), p = the chance that THIS touch is a predator given everything felt so far.
So the right curve is whatever the world's statistics make it; nobody writes it.

Schooled: only the 5 rule numbers (plastic.Rule) on the frozen startle part (library/parts/habit_startle_s<seed>), as in rung 2.
Tests: (1) does the rule follow the world? train in TWIG=30 and TWIG=300 worlds; the learned recovery time should be longer for long twigs;
cross-test each rule in the other world (each should be cheaper at home); (2) prices: CB/CS 1 vs 4; (3) cost, bites and wasted startles
on fresh worlds against always-startle, never-startle, the frozen part (no plasticity) and the hand-curve rule from rung 2.
  SEED=1 TWIG=30 python neurons/habit_world.py           -> neurons/runs/world_t30_s1.pt, neurons/results/world_t30_s1.json
  python neurons/habit_world.py cross                     -> neurons/results/world_cross.json
"""
import os, sys, json, time, math, glob
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import typed as TY, plastic as PL, habit_school as HS
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
E = lambda k, d: type(d)(os.environ.get(k, d))
SEED, TWIG, PP, CB, CS = E('SEED', 1), E('TWIG', 30.0), E('PP', 0.12), E('CB', 1.0), E('CS', 1.0)
STEPS, LR, BATCH, T, TAG = E('STEPS', 600), E('LR', 0.03), E('BATCH', 16), E('T', 400), E('TAG', '')
NS = [12, 16]; MS = [0.5, 0.75, 1.0, 2.0, 3.0]; PON, C = HS.PON, HS.C


def world(N, rng, T=T, twig=None, pp=None):
    """-> events [(t, kind, angle, danger, source id)]"""
    twig = TWIG if twig is None else twig; pp = PP if pp is None else pp
    want = int(rng.integers(1, 3)); twigs = []; ev = []; t = int(rng.integers(2, 8)); sid = 0
    def spawn(t0):
        nonlocal sid; sid += 1; return dict(a=rng.uniform(0, 2 * np.pi), k=int(rng.integers(0, C)), end=t0 + rng.exponential(twig), id=sid)
    twigs = [spawn(0) for _ in range(want)]
    while t < T - PON - 4:
        twigs = [w for w in twigs if w['end'] > t]
        while len(twigs) < want: twigs.append(spawn(t))
        if rng.random() < 0.08: t += int(rng.integers(20, 60)); continue
        if rng.random() < pp:
            sid += 1; ev.append((t, int(rng.integers(0, C)), rng.uniform(0, 2 * np.pi), 1, sid))
        else:
            w = twigs[int(rng.integers(0, len(twigs)))]; ev.append((t, w['k'], w['a'], 0, w['id']))
        t += PON + int(rng.integers(3, 11))
    return ev


def render(evs, N, T=T):
    """batch of event lists -> X [B, T, N, C], pulse table P [n, 4] (b, t, danger, row into U), U [n, N] unit bumps"""
    B = len(evs); X = np.zeros((B, T, N, C), np.float32); P, U = [], []
    for b, ev in enumerate(evs):
        for (t, k, a, dng, _) in ev:
            u = HS.bump(a, N); X[b, t:t + PON, :, k] = u; P.append((b, t, dng)); U.append(u / (u @ u))
    return torch.tensor(X), P, torch.tensor(np.array(U, np.float32))


def responses(o, P, U):
    """startle per touch: the read-out's bump height on ticks t+1..t+PON (habit_school.response, batched)"""
    rows = torch.stack([o[b, t + 1:t + 1 + PON].mean(0) for (b, t, _) in P]); return (rows * U).sum(-1)


def cost(r, P, cb=None, cs=None):
    cb = CB if cb is None else cb; cs = CS if cs is None else cs
    d = torch.tensor([float(x[2]) for x in P]); rc = r.clamp(0, 1.2)
    c = cb * d * (1 - rc).clamp(min=0) ** 2 + cs * (1 - d) * rc ** 2
    return c, d


@torch.no_grad()
def score(p, rule, N, m, seed, twig, B=48, fixed=None, cb=None, cs=None):
    """mean cost per touch, bites (predator touches with startle < 0.5), wasted startles (twig touches with startle > 0.5) on fresh worlds.
    fixed = a constant startle (always 1 / never 0) instead of the ring"""
    rng = np.random.default_rng(seed); evs = [world(N, rng, twig=twig) for _ in range(B)]; X, P, U = render(evs, N)
    if fixed is None:
        ring = PL.PlasticRing(p, N, m, np.random.default_rng(seed + 1), B, rule=rule)
        o = torch.stack([ring.step(X[:, t]) for t in range(X.shape[1])], 1); r = responses(o, P, U)
    else: r = torch.full((len(P),), float(fixed))
    c, d = cost(r, P, cb, cs)
    return dict(cost=round(float(c.mean()), 4), bitten=round(float(((r < 0.5) & (d > 0)).float().sum() / d.sum()), 3),
                wasted=round(float(((r > 0.5) & (d == 0)).float().sum() / (1 - d).sum()), 3), predator_share=round(float(d.mean()), 3))


def name_of(): return f'world_t{TWIG:g}' + ('' if CB == CS else f'_cb{CB:g}') + TAG + f'_s{SEED}'


def train():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 99); name = name_of()
    p = HS.load_base(f'startle_s{SEED}'); rule = PL.Rule(); opt = torch.optim.Adam(rule.parameters(), lr=LR); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        N = int(rng.choice(NS)); m = float(rng.choice(MS))
        X, P, U = render([world(N, rng) for _ in range(BATCH)], N)
        ring = PL.PlasticRing(p, N, m, rng, BATCH, rule=rule)
        o = torch.stack([ring.step(X[:, t], TY.W2.NOISE) for t in range(X.shape[1])], 1)
        c, _ = cost(responses(o, P, U), P); loss = c.mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(rule.parameters(), 1.0); opt.step()
        if step % 50 == 0 or step == 1:
            hist.append(dict(step=step, N=N, m=m, loss=round(loss.item(), 5), **rule.describe()))
            print(f'{name} step {step} N {N} m {m} loss {loss.item():.4f} {rule.describe()} {time.time() - t0:.0f}s', flush=True)
    HS.save(name, p, rule, None)
    sc = {f'home_N{N}_m{m:g}': score(p, rule, N, m, 9000 + N, TWIG) for N, m in ((16, 1.0), (16, 0.5), (16, 3.0), (24, 1.0))}
    sc['probe_N16_m1'] = HS.probe(p, rule, None, 16, 1.0, 4258)       # the rung-2 hallmarks, for reference (not trained on)
    for k, v in sc.items(): print(name, k, v, flush=True)
    json.dump(dict(name=name, env=dict(SEED=SEED, TWIG=TWIG, PP=PP, CB=CB, CS=CS, STEPS=STEPS, LR=LR, T=T), rule=rule.describe(), hist=hist, scores=sc,
                   minutes=round((time.time() - t0) / 60, 1)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


def cross():
    """every trained world rule, the hand-curve rule (rung 2), the frozen part, always and never, in each world, at N 16, 1x and 1/2x"""
    out = {}; runs = sorted(os.path.basename(f)[:-3] for f in glob.glob(f'{HERE}/runs/world_t*.pt'))
    for twig in (30.0, 300.0):
        for cb, cs in ((6.0, 1.0),):
            w = f'twig{twig:g}_cb{cb:g}'; out[w] = {}
            for seed in (1, 2, 3):
                p = HS.load_base(f'startle_s{seed}'); _, hand, _ = HS.load_mods(f'habit_links_on_startle_s{seed}_s{seed}')
                arms = dict(frozen_part=None, hand_curve_rule=hand)
                for r in runs:
                    if r.endswith(f'_s{seed}'): arms[r[:-3]] = HS.load_mods(r)[1]
                for a, rule in arms.items():
                    for m in (1.0, 0.5):
                        out[w].setdefault(f'{a}_m{m:g}', []).append(score(p, rule, 16, m, 7000 + seed, twig, cb=cb, cs=cs))
            for fx, nm in ((1.0, 'always'), (0.0, 'never')): out[w][nm] = [score(None, None, 16, 1.0, 7000 + s, twig, fixed=fx, cb=cb, cs=cs) for s in (1, 2, 3)]
            for k, v in out[w].items(): print(w, k, 'cost', [x['cost'] for x in v], 'bitten', [x['bitten'] for x in v], 'wasted', [x['wasted'] for x in v], flush=True)
    json.dump(out, open(f'{HERE}/results/world_cross.json', 'w'), indent=1)


if __name__ == '__main__':
    cross() if sys.argv[1:2] == ['cross'] else train()
