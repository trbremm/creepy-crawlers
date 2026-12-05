"""Super bug, step 1: integration by broadcast transmitters (owner, 2026-12-05: "let's make a super bug, and work hard on the integration
volumes and methods. We might need more neurotransmitters").
  KIND=k4 SEED=1 python superbug.py     -> runs/superbug_<kind>_<seed>.npz, results/superbug_<kind>_<seed>.json
The six frozen skill brains of creature.py (flee, avoid, warm, trail, listen, seek) all run every step, each on its own senses (as in hub.py).
What is learned is only HOW THEY SHARE THE BODY. The method tested here: a few "transmitters" (like dopamine, octopamine, serotonin: one
number each, broadcast to every unit) and one "receptor" row per skill unit that turns the transmitter levels into that unit's gain.
  transmitter k:  level c_k moves towards sigmoid(W_k . drives + b_k) at its own learned speed a_k (fast = alarm, slow = mood)
  unit i:         gain g_i = sigmoid(R_i . c + r_i);  body command = clip(sum_i g_i * command_i, -1, 1)
Drives: the same 6 summary senses the hub and the learned chooser get (predator nearness, strongest antenna, cold, scent, ear, hunger).
A unit with gain 0 is quiet; this is "quiet when idle" (catalog law 8) made learnable, with the transmitters as the only path from drives to gains.
Arms (KIND):  k0  no transmitter, six fixed gains (a static blend), 6 numbers
              k1 / k2 / k4  1, 2 or 4 transmitters: 20 / 34 / 62 numbers        (K*6 + K + K + 6*K + 6)
              direct  each unit's gain reads the 6 drives itself, no shared transmitters and no memory: 42 numbers
Flavour arms (owner, 2026-12-06: "Add your suggestion"; from moire-cells steps Q1 and G3): ONE transmitter substance with a flavour angle.
Every drive releases the substance in its own learned flavour phi_j with a learned amount a_j (signed); one learned fading speed for all.
              fv  flavours add as VECTORS (Q1): level c (2 numbers) moves towards sum_j a_j drive_j (cos phi_j, sin phi_j); unit i prefers
                  the flavour theta_i and hears beta_i * c . (cos theta_i, sin theta_i); opposite flavours cancel. 31 numbers.
              ft  addressing by TUNING (G3): each drive's release fades by itself (6 levels m_j); unit i hears flavour phi_j with the
                  weight exp(-(1 - cos(theta_i - phi_j)) / width_i^2): only near-matching flavours are heard; a_j's sign makes a drive
                  excite or quiet every unit tuned to it. 31 numbers.
Training (the hub's recipe, shorter): 1 copy: fit the gains to the hand switch's choice (one unit on, the rest off) on 24 recorded days;
2 better: evolution (ES, POP 32, K 3 days of 30 s, GENS 40) on the day's points if alive at the end, else 0. World: creature.py, REFRACT 20.
Tests (60 s days, NW (60) worlds 300000.., the same for every arm, per-world scores kept for paired comparisons): bug; bug after copying only;
hand switch; seek + flee + avoid with the hand switch. Then, on 10 worlds: each transmitter's time constant, its correlation with each
drive, and each unit's mean gain while the hand switch would have chosen each skill."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
os.environ.setdefault('REFRACT', '20')
import creature as C, creature_arb as A
E = os.environ.get
NS, ND = len(C.SK), 6
sig = lambda z: 1 / (1 + np.exp(-z))


def tuning(th, phi, w, xp=np):
    """How strongly a unit preferring flavour th hears flavour phi (1 = the same flavour); width = 0.3 + |w|."""
    return xp.exp(-(1 - xp.cos(th[:, None] - phi[None, :])) / (0.3 + abs(w[:, None])) ** 2)


def shapes(kind):
    if kind == 'direct': return dict(R=(NS, ND), r=(NS,))
    if kind == 'fv': return dict(phi=(ND,), a=(ND,), l=(1,), th=(NS,), beta=(NS,), r=(NS,))
    if kind == 'ft': return dict(phi=(ND,), a=(ND,), l=(1,), th=(NS,), w=(NS,), r=(NS,))
    K = int(kind[1:]); return dict(r=(NS,)) if K == 0 else dict(W=(K, ND), b=(K,), l=(K,), R=(NS, K), r=(NS,))


def npar(kind): return sum(int(np.prod(s)) for s in shapes(kind).values())


def unpack(kind, th):
    p, i = {}, 0
    for k, s in shapes(kind).items(): n = int(np.prod(s)); p[k] = th[i:i + n].reshape(s); i += n
    return p


class Bug:
    def __init__(self, kind, theta, rec=False): self.kind, self.p, self.rec = kind, unpack(kind, theta), rec; self.reset()

    def reset(self): self.c = np.zeros(self.p['W'].shape[0]) if 'W' in self.p else np.zeros(2) if self.kind == 'fv' else np.zeros(ND) if self.kind == 'ft' else None; self.tr = []

    def __call__(self, x, hunger, cold, cmds):
        p = self.p; f = A.feats(x, hunger, cold)
        if self.kind == 'direct': g = sig(p['R'] @ f + p['r'])
        elif self.kind == 'fv':
            af = p['a'] * f; self.c = self.c + sig(p['l'][0]) * (np.array([af @ np.cos(p['phi']), af @ np.sin(p['phi'])]) - self.c)
            g = sig(p['beta'] * (self.c[0] * np.cos(p['th']) + self.c[1] * np.sin(p['th'])) + p['r'])
        elif self.kind == 'ft':
            self.c = self.c + sig(p['l'][0]) * (f - self.c); g = sig(tuning(p['th'], p['phi'], p['w']) @ (p['a'] * self.c) + p['r'])
        elif self.c is None: g = sig(p['r'])
        else: self.c = self.c + sig(p['l']) * (sig(p['W'] @ f + p['b']) - self.c); g = sig(p['R'] @ self.c + p['r'])
        if self.rec: self.tr.append((f, None if self.c is None else self.c.copy(), g, C.SK.index(C.wanted(x, hunger, cold, C.SK)[0])))
        return float(np.clip(g @ cmds, -1, 1))


def record_hand(B, seeds):
    """Days run by the hand switch: the drives at every step and which skill the switch chose."""
    F, Y = [], []
    for s in seeds:
        sf, sy = [], []

        class Rec:
            def reset(self): pass

            def __call__(self, x, hunger, cold, cmds):
                i = C.SK.index(C.wanted(x, hunger, cold, C.SK)[0]); sf.append(A.feats(x, hunger, cold)); sy.append(i); return float(cmds[i])
        C.run(B, s, mode='hub', arb=Rec(), secs=30); F.append(np.array(sf)); Y.append(np.array(sy))
    return [f for f in F if len(f) > 220], [y for f, y in zip(F, Y) if len(f) > 220]


def imitate(kind, F, Y, seed, steps=1500, win=200, nb=16):
    """Fit the gains to the hand switch's choice (chosen unit 1, the others 0)."""
    import torch, torch.nn.functional as Fn
    torch.manual_seed(seed); rng = np.random.default_rng(seed); SC = dict(W=0.5, R=0.5, phi=2.0, th=2.0, a=1.0, beta=1.0, w=0.5); P = {k: torch.nn.Parameter(torch.randn(*s) * SC.get(k, 0.0) + (-1.0 if k == 'l' else 0.0)) for k, s in shapes(kind).items()}
    opt = torch.optim.Adam(P.values(), lr=1e-2); loss = torch.zeros(())
    for it in range(steps):
        idx = rng.integers(0, len(F), nb); t0 = [int(rng.integers(0, len(F[i]) - win)) for i in idx]
        X = torch.tensor(np.stack([F[i][t:t + win] for i, t in zip(idx, t0)]), dtype=torch.float32); T = Fn.one_hot(torch.tensor(np.stack([Y[i][t:t + win] for i, t in zip(idx, t0)])), NS).float()
        if kind == 'direct': G = X @ P['R'].T + P['r']
        elif kind == 'fv':
            E = torch.stack([P['a'] * torch.cos(P['phi']), P['a'] * torch.sin(P['phi'])], 1); H = torch.stack([torch.cos(P['th']), torch.sin(P['th'])], 1) * P['beta'][:, None]; c = torch.zeros(nb, 2); out = []
            for t in range(win): c = c + torch.sigmoid(P['l']) * (X[:, t] @ E - c); out.append(c @ H.T + P['r'])
            G = torch.stack(out, 1)
        elif kind == 'ft':
            Wt = tuning(P['th'], P['phi'], P['w'], torch) * P['a'][None, :]; c = torch.zeros(nb, ND); out = []
            for t in range(win): c = c + torch.sigmoid(P['l']) * (X[:, t] - c); out.append(c @ Wt.T + P['r'])
            G = torch.stack(out, 1)
        elif 'W' not in P: G = P['r'].expand(nb, win, NS)
        else:
            c = torch.zeros(nb, P['W'].shape[0]); out = []
            for t in range(win): c = c + torch.sigmoid(P['l']) * (torch.sigmoid(X[:, t] @ P['W'].T + P['b']) - c); out.append(c @ P['R'].T + P['r'])
            G = torch.stack(out, 1)
        loss = Fn.binary_cross_entropy_with_logits(G[:, 20:], T[:, 20:]); opt.zero_grad(); loss.backward(); opt.step()
        if it % 500 == 0: print(f'copying the hand switch: step {it}  loss {float(loss):.3f}', flush=True)
    return np.concatenate([P[k].detach().numpy().ravel() for k in shapes(kind)]).astype(float), float(loss)


def days(B, seeds, kind=None, theta=None, **kw):
    """Per-world scores (points if alive, else 0) and averages."""
    r = [C.run(B, s, mode='hub', arb=Bug(kind, theta), **kw) if theta is not None else C.run(B, s, **kw) for s in seeds]; f = [float(A.fair(q)) for q in r]
    return dict(score=float(np.mean(f)), sem=float(np.std(f) / np.sqrt(len(f))), food=float(np.mean([q['food'] for q in r])), cache=float(np.mean([q['cache'] for q in r])), mate=float(np.mean([q['mate'] for q in r])),
                cold_s=float(np.mean([q['cold_s'] for q in r])), caught=float(np.mean([q['caught'] for q in r])), touch=float(np.mean([q['touch'] / (q['alive_s'] / C.DT) for q in r])), per_world=f, n=len(r))


def readout(B, kind, theta, seeds):
    """What the transmitters mean: time constants, correlation with each drive, and each unit's gain while the hand switch would pick each skill."""
    F, Cs, G, Y = [], [], [], []
    for s in seeds:
        bug = Bug(kind, theta, rec=True); C.run(B, s, mode='hub', arb=bug)
        for f, c, g, y in bug.tr: F.append(f); G.append(g); Y.append(y); Cs.append(c if c is not None else np.zeros(0))
    F, Cs, G, Y = np.array(F), np.array(Cs), np.array(G), np.array(Y); out = dict(drives=['predator', 'antenna', 'cold', 'scent', 'ear', 'hunger'], skills=list(C.SK))
    out['gain_when_switch_would_pick'] = {C.SK[y]: G[Y == y].mean(0).round(3).tolist() for y in range(NS) if (Y == y).any()}
    out['params'] = {k: np.round(v, 3).tolist() for k, v in unpack(kind, theta).items()}
    if Cs.shape[1]:
        p = unpack(kind, theta); out['time_constant_s'] = (C.DT / sig(p['l'])).round(3).tolist()
        cc = lambda a, b: 0.0 if a.std() < 1e-9 or b.std() < 1e-9 else float(np.corrcoef(a, b)[0, 1])
        out['corr_transmitter_drive'] = [[round(cc(Cs[:, k], F[:, j]), 2) for j in range(ND)] for k in range(Cs.shape[1])]; out['level_mean_sd'] = [[round(float(Cs[:, k].mean()), 3), round(float(Cs[:, k].std()), 3)] for k in range(Cs.shape[1])]
    return out


def main():
    kind, seed, gens, pop, K, secs, NW = E('KIND', 'k4'), int(E('SEED', '1')), int(E('GENS', '40')), int(E('POP', '32')), int(E('K', '3')), float(E('SECS', '30')), int(E('NW', '60'))
    A.SCORE = 'alive'; name = f'superbug_{kind}_{seed}' + E('TAG', '')
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    B = C.load(1); t0 = time.time(); n = npar(kind); F, Y = record_hand(B, range(600_000 + 100 * seed, 600_000 + 100 * seed + 24)); theta, bce = imitate(kind, F, Y, seed); copy = theta.copy()
    cfg = dict(kind=kind, seed=seed, gens=gens, pop=pop, K=K, secs=secs, nparams=n, refract=C.REFRACT, copy_loss=bce, score='alive', recorded_days=len(F)); print(json.dumps(cfg), flush=True)
    rng = np.random.default_rng(seed + 4100); sigma, lr = 0.1, 0.05; m, v, b1, b2, hist = np.zeros(n), np.zeros(n), 0.9, 0.999, []
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = days(B, range(100_000, 100_016), kind, theta, secs=secs); hist.append(dict(gen=gen, **{k: s[k] for k in ('score', 'food', 'mate', 'caught')}))
            print(f"gen {gen:4d}  score {s['score']:6.2f}  food {s['food']:4.1f} mate {s['mate']:4.2f} caught {s['caught']:4.0%}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        Fs = np.array([np.mean([A.fair(C.run(B, gseed + j, mode='hub', arb=Bug(kind, th), secs=secs)) for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(Fs)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, copy=copy, kind=kind)
    S0 = range(300_000, 300_000 + NW)
    out = dict(bug=days(B, S0, kind, theta), bug_copy_only=days(B, S0, kind, copy), hand_switch=days(B, S0), seek_flee_avoid=days(B, S0, have=('flee', 'avoid', 'seek')))
    json.dump(dict(config=cfg, history=hist, test=out, readout=readout(B, kind, theta, range(300_000, 300_010)), readout_copy=readout(B, kind, copy, range(300_000, 300_010)), seconds=round(time.time() - t0)),
              open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    for k, q in out.items(): print(f"--- {name} ({n} numbers) {k:16s} score {q['score']:6.1f} +-{q['sem']:.1f}  food {q['food']:4.1f} cache {q['cache']:4.2f} mate {q['mate']:4.2f} cold {q['cold_s']:4.1f}s caught {q['caught']:4.0%} touching {q['touch']:3.0%}", flush=True)


if __name__ == '__main__':
    main()
