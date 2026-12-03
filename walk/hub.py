"""The hub: one learned volume between the skill brains and the body (owner: "The hub", LOG 2026-12-04).
  SEED=1 python hub.py
It replaces three hand-made pieces of creature.py at once:
  the chooser      (which skill gets the body)        -> the hub sees all six skill commands every step and makes one command
  the attention    (which senses a skill is shown)    -> every skill brain always sees only its own senses; the hub decides whose command counts
  the stickiness   (stay with a choice)               -> the hub is recurrent, so it can hold a choice for a while
Shape: a RING of N (24) units, each wired only to itself and 2 neighbours each side by ONE shared 5-weight rule, with a learned leak
(as `ring` in memschool.py). In: 12 numbers = 6 summary senses (predator nearness, strongest antenna, cold, strongest scent tip,
loudest ear x 5, hunger) + the six skill brains' turn commands. Out: the turn command for the body. 24*12+24 + 5 + 1 + 24+1 = 343 numbers.
Training, as arbiter v2:
  1 copy   the hub first learns to imitate the hand-written switch (gradient descent on recorded days: what the switch sent to the body)
  2 better evolution (ES, POP 32, K 3 days of 30 s) on score = the day's points if alive at the end, else 0
World: creature.py with REFRACT (20) s: after a visit the mate moves away and is silent for 20 s, so farming the mate pays less.
Tests (60 s days, N (30) worlds; everything under the same rules): hub; hub after copying only; hand switch; learned chooser arbiter_3_v2;
seek + flee + avoid; with the other creatures' brains; on three leg sets. Then a lesion map: 6 neighbouring units silenced at each
of the 24 positions, and which skill loses most of its share of the body.
Outputs runs/hub_<seed>.npz, results/hub_<seed>.json."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
os.environ.setdefault('REFRACT', '20')
import creature as C, creature_arb as A
E = os.environ.get
N, NIN = int(E('N', '24')), 12


def unpack(th):
    i = N * NIN; return th[:i].reshape(N, NIN), th[i:i + N], th[i + N:i + N + 5], th[i + N + 5], th[i + N + 6:i + 2 * N + 6], th[i + 2 * N + 6]


NPAR = N * NIN + N + 5 + 1 + N + 1


class Hub:
    def __init__(self, theta, mask=None): self.p = unpack(theta); self.mask = mask; self.reset()

    def reset(self): self.h = np.zeros(N)

    def __call__(self, x, hunger, cold, cmds):
        W, b, k, lk, v, c = self.p; f = np.concatenate([A.feats(x, hunger, cold), cmds]); hp = np.concatenate([self.h[-2:], self.h, self.h[:2]])
        r = k[0] * hp[:-4] + k[1] * hp[1:-3] + k[2] * hp[2:-2] + k[3] * hp[3:-1] + k[4] * hp[4:]
        self.h = self.h + (1 / (1 + np.exp(-lk))) * (np.tanh(W @ f + b + r) - self.h)
        if self.mask is not None: self.h = self.h * self.mask
        return float(np.tanh(v @ self.h + c))


def record_hand(B, seeds):
    """Days run by the hand switch, recording what the hub would see and what the switch sent to the body."""
    F, U = [], []
    for s in seeds:
        seq_f, seq_u = [], []

        class Rec:
            def reset(self): pass

            def __call__(self, x, hunger, cold, cmds):
                k = C.wanted(x, hunger, cold, C.SK)[0]; seq_f.append(np.concatenate([A.feats(x, hunger, cold), cmds])); u = float(cmds[C.SK.index(k)]); seq_u.append(u); return u
        C.run(B, s, mode='hub', arb=Rec(), secs=30); F.append(np.array(seq_f)); U.append(np.array(seq_u))
    return F, U


def imitate(F, U, seed, steps=1500):
    import torch, torch.nn.functional as Fn
    torch.manual_seed(seed); T = min(len(f) for f in F); X = torch.tensor(np.stack([f[:T] for f in F]), dtype=torch.float32); Y = torch.tensor(np.stack([u[:T] for u in U]), dtype=torch.float32)
    W = torch.nn.Parameter(torch.randn(N, NIN) * 0.3); b = torch.nn.Parameter(torch.zeros(N)); k = torch.nn.Parameter(torch.randn(5) * 0.3); lk = torch.nn.Parameter(torch.tensor(0.0))
    v = torch.nn.Parameter(torch.randn(N) * 0.3); c = torch.nn.Parameter(torch.tensor(0.0)); opt = torch.optim.Adam([W, b, k, lk, v, c], lr=1e-2)
    for it in range(steps):
        h = torch.zeros(X.shape[0], N); loss = 0.0; t0 = np.random.randint(0, T - 200)
        for t in range(t0, t0 + 200):
            r = Fn.conv1d(Fn.pad(h[:, None, :], (2, 2), mode='circular'), k[None, None, :])[:, 0, :]; h = h + torch.sigmoid(lk) * (torch.tanh(X[:, t] @ W.T + b + r) - h)
            loss = loss + ((torch.tanh(h @ v + c) - Y[:, t]) ** 2).mean()
        opt.zero_grad(); (loss / 200).backward(); opt.step()
        if it % 300 == 0: print(f'copying the hand switch: step {it}  mean squared error {float(loss) / 200:.3f}', flush=True)
    return np.concatenate([p.detach().numpy().ravel() for p in (W, b, k, lk.reshape(1), v, c.reshape(1))]), float(loss) / 200


def test(B, seeds, theta=None, **kw):
    return A.test(B, seeds, mode='hub', arb=Hub(theta), **kw) if theta is not None else A.test(B, seeds, **kw)


def main():
    seed, gens, pop, K, secs, NW = int(E('SEED', '1')), int(E('GENS', '80')), int(E('POP', '32')), int(E('K', '3')), float(E('SECS', '30')), int(E('NW', '30'))
    A.SCORE = 'alive'; name = f'hub_{seed}' + E('TAG', '')
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    B = C.load(1); t0 = time.time(); F, U = record_hand(B, range(600_000 + 100 * seed, 600_000 + 100 * seed + 24)); theta, mse = imitate(F, U, seed); copy = theta.copy()
    cfg = dict(seed=seed, gens=gens, pop=pop, K=K, secs=secs, n_units=N, nparams=NPAR, refract=C.REFRACT, copy_mse=mse, score='alive'); print(json.dumps(cfg), flush=True)
    rng = np.random.default_rng(seed + 3100); sigma, lr = 0.05, 0.03; m, v, b1, b2, hist = np.zeros(NPAR), np.zeros(NPAR), 0.9, 0.999, []
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(B, range(100_000, 100_008), theta, secs=secs); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  score {s['fair']:6.2f}  food {s['food']:4.1f} mate {s['mate']:4.2f} caught {s['caught']:4.0%}  " + ' '.join(f"{a}:{b:.0%}" for a, b in s['use'].items()) + f"  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, NPAR)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        Fs = np.array([np.mean([A.fair(C.run(B, gseed + j, mode='hub', arb=Hub(th), secs=secs)) for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(Fs)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, copy=copy)
    S0 = range(300_000, 300_000 + NW); arb3 = A.make(np.load(f'{HERE}/runs/arbiter_3_v2.npz')['theta'])
    out = dict(hub=test(B, S0, theta), hub_copy_only=test(B, S0, copy), hand_switch=test(B, S0), learned_chooser_arbiter_3_v2=A.test(B, S0, mode='learned', arb=arb3),
               seek_flee_avoid=test(B, S0, have=('flee', 'avoid', 'seek')))
    for o in (2, 3): out[f'hub_with_brains_{o}'] = test(C.load(o), S0, theta)
    for ls in (1, 2, 3): out[f'hub_legs{ls}'] = test(B, range(300_000, 300_010), theta, body='legs', legs=np.load(f'{HERE}/runs/target_legg_6_{ls}.npz')['theta'])
    lesion = []
    for st in range(N):
        mk = np.ones(N); mk[[(st + j) % N for j in range(6)]] = 0; q = A.test(B, range(300_000, 300_010), mode='hub', arb=Hub(theta, mk)); lesion.append(dict(start=st, score=q['fair'], use=q['use']))
    json.dump(dict(config=cfg, history=hist, test=out, lesion=lesion, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    for k, q in out.items(): print(f"--- {name} {k:30s} score {q['fair']:6.1f} +-{q['sem']:.1f}  food {q['food']:4.1f} cache {q['cache']:4.2f} mate {q['mate']:4.2f} cold {q['cold_s']:4.1f}s caught {q['caught']:4.0%} touching {q['touch']:3.0%}  " + ' '.join(f"{a}:{b:.0%}" for a, b in q['use'].items()), flush=True)
    print(f'--- {name} lesion (6 neighbours silenced, start 0..23): ' + ' '.join(f"{q['score']:.1f}" for q in lesion), flush=True)


if __name__ == '__main__':
    main()
