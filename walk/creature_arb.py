"""A learned arbiter for the combined creature (LOG 2026-12-03 01:10).  SEED=1 python creature_arb.py
The six skill brains stay frozen. Only the chooser is trained: a small net that looks at six summary numbers and names the skill
that gets the body (and, through the mask, the senses) for this step.
  inputs: predator nearness, strongest antenna, cold, strongest scent tip, loudest ear * 5, hunger
  net:    6 -> 8 tanh -> 6 scores, the highest wins.  110 numbers.
Score ("fair" score, used for training AND for every comparison in this file): the day's points (food 1, cache 5, mate 3,
-0.1 per second fully cold) - 10 if caught. The first comparison showed that without a price on dying the reckless forager wins.
Training: creature built from skill-brain seed BRAINS (1), ES with POP (32), K (3) worlds of SECS (30) per candidate, GENS (80).
Tests (60 s days, N (30) worlds, never seen in training): learned arbiter; hand-written `switch`; seek alone; seek + flee + avoid;
the learned arbiter with the other two creatures' brains (does a chooser trained with one set of brains work with another?);
how much of the day each skill runs the body; and the learned arbiter on three leg sets.
Outputs runs/arbiter_<seed>.npz, results/arbiter_<seed>.json."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import creature as C
E = os.environ.get
NA = 6 * 8 + 8 + 8 * 6 + 6


def make(theta):
    W1, b1, W2, b2 = theta[:48].reshape(8, 6), theta[48:56], theta[56:104].reshape(6, 8), theta[104:110]

    def arb(x, hunger, cold):
        f = np.array([x[5], x[6:11].max(), cold, x[11:13].max(), 5 * x[16:18].max(), hunger]); return C.SK[int(np.argmax(W2 @ np.tanh(W1 @ f + b1) + b2))]
    return arb


def fair(q): return q['points'] - 10.0 * q['caught']


def test(B, seeds, **kw):
    r = [C.run(B, s, **kw) for s in seeds]; f = np.array([fair(q) for q in r])
    return dict(fair=float(f.mean()), sem=float(f.std() / np.sqrt(len(f))), points=float(np.mean([q['points'] for q in r])), food=float(np.mean([q['food'] for q in r])), cache=float(np.mean([q['cache'] for q in r])),
                mate=float(np.mean([q['mate'] for q in r])), cold_s=float(np.mean([q['cold_s'] for q in r])), caught=float(np.mean([q['caught'] for q in r])), touch=float(np.mean([q['touch'] / (q['alive_s'] / C.DT) for q in r])),
                use={k: float(np.mean([q['use'][k] for q in r])) for k in C.SK}, n=len(r))


def main():
    seed, bs, gens, pop, K, secs, N = int(E('SEED', '1')), int(E('BRAINS', '1')), int(E('GENS', '80')), int(E('POP', '32')), int(E('K', '3')), float(E('SECS', '30')), int(E('N', '30'))
    name = f'arbiter_{seed}' + E('TAG', '')
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    B = C.load(bs); rng = np.random.default_rng(seed + 2300); theta = np.concatenate([rng.standard_normal(48) * 0.5, np.zeros(8), rng.standard_normal(48) * 0.5, np.zeros(6)]); n = NA; sigma, lr = 0.1, 0.05
    cfg = dict(seed=seed, brains=bs, gens=gens, pop=pop, K=K, secs=secs, nparams=n, death=10.0); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(B, range(100_000, 100_008), mode='learned', arb=make(theta), secs=secs); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  fair score {s['fair']:6.2f}  food {s['food']:4.1f} caught {s['caught']:4.0%}  " + ' '.join(f"{a}:{b:.0%}" for a, b in s['use'].items()) + f"  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([fair(C.run(B, gseed + j, mode='learned', arb=make(th), secs=secs)) for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, brains=bs)
    S0 = range(300_000, 300_000 + N); arb = make(theta); out = dict(learned=test(B, S0, mode='learned', arb=arb), hand_switch=test(B, S0), seek_alone=test(B, S0, have=('seek',)), seek_flee_avoid=test(B, S0, have=('flee', 'avoid', 'seek')))
    for o in (2, 3):
        if o != bs: out[f'learned_with_brains_{o}'] = test(C.load(o), S0, mode='learned', arb=arb)
    for ls in (1, 2, 3): out[f'learned_legs{ls}'] = test(B, range(300_000, 300_010), mode='learned', arb=arb, body='legs', legs=np.load(f'{HERE}/runs/target_legg_6_{ls}.npz')['theta'])
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    for k, q in out.items(): print(f"--- {name} {k:24s} fair {q['fair']:6.1f} +-{q['sem']:.1f}  points {q['points']:5.1f} food {q['food']:4.1f} cache {q['cache']:4.2f} mate {q['mate']:4.2f} cold {q['cold_s']:4.1f}s caught {q['caught']:4.0%} touching {q['touch']:3.0%}  " + ' '.join(f"{a}:{b:.0%}" for a, b in q['use'].items()), flush=True)


if __name__ == '__main__':
    main()
