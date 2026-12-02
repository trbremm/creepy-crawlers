"""Practice in dreams (Python port of the reviewer's idea; written from the review's description, not from walk/web/):
a creature that has lost legs keeps using its rule, but in the background runs the evolution strategy on an imagined copy of
its *current* body, and adopts a dreamed rule only if it beats the rule in use on the same imagined episodes. A per-body
memory keeps the best rule for each body it has had, so restoring a leg can give the original rule back.

Task: food seeking (milli_es.food_course; the command is the bearing to the next item). Score: food items per minute.
Bodies: the crawler as a millipede with n/2 segments (milli.py, same legs and physics; support by the original rule).
Rows (env ROWS or default): 4 legs; 6 legs with 2 neighbouring legs lost (left front + left middle); 6 legs with 1 lost
(left middle); 12 legs with 1 lost (left, 3rd pair); and "restore": dream on 6 legs with 1 lost, then the leg comes back.
Each cell: DREAMERS (5) dreamers (different ES seeds), tested on FOODSEEDS (20) food layouts of TEST_S (60) s each.
Dream budget: DGENS (40) generations x POP (32) candidates x 2 imagined episodes of DREAM_S (20) s, i.e. 51,200 simulated
seconds; every 10 generations the dreamed rule is compared with the rule in use on 4 fixed imagined episodes and adopted
if better. All dreaming runs batched in torch (DEVICE: cuda if available): all dreamers in lockstep and all food layouts
in one batch (dream_all; dream() is the one-dreamer version, kept for reference).
python dream.py RULE=<run in runs/> -> results/dream_<rule>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import milli, milli_es, milli_torch as MT
E = os.environ.get
dev = torch.device(E('DEVICE', 'cuda' if torch.cuda.is_available() else 'cpu')); DT_ = torch.float32
BODIES = {'4 legs': (2, ()), '6 legs, 2 neighbouring lost': (3, (0, 2)), '6 legs, 1 lost': (3, (2,)), '12 legs, 1 lost': (6, (4,))}


def food_rate(thetas, ns, dead, seeds, secs, stiff):
    """Food per minute for each rule (rows of thetas) on each seed (start state + food layout). Returns (len(thetas), len(seeds)).
    seeds may be a list (the same seeds for every rule) or an array (R, S) (each rule its own seeds). All rules x seeds run as
    one batch (same results as one batch per seed: rows are independent)."""
    th = np.asarray(thetas, float); R = len(th); sd = np.broadcast_to(np.asarray(seeds), (R, np.asarray(seeds).shape[-1])); S = sd.shape[1]
    n = 2 * ns; steps = int(secs / milli.DT); al = torch.ones(n, dtype=torch.bool, device=dev); al[list(dead)] = False
    cache = {}
    for s in np.unique(sd):
        env = milli.Millipede(ns); env.reset(int(s))
        cache[s] = (env.a.copy(), np.random.default_rng(int(s) + 1).uniform(0, 2 * np.pi, n), milli_es.food_course(np.random.default_rng(int(s) + 3)))
    flat = sd.reshape(-1); T = lambda z: torch.tensor(np.asarray(z), dtype=DT_, device=dev)
    r = MT.rollout_batch(T(np.repeat(th, S, 0)), ns, steps, T([cache[s][0] for s in flat]), T([cache[s][1] for s in flat]), stiff=stiff, alive=al,
                         food=np.stack([cache[s][2] for s in flat]))
    return (r[3].cpu().numpy() / (secs / 60)).reshape(R, S)


def dream_all(theta, ns, dead, stiff, seeds, gens, pop, secs, sigma=0.05, lr=0.03):
    """All dreamers in lockstep, one batch per step: the same arithmetic as dream() for each seed (own noise, own imagined
    episodes, own comparisons), only evaluated together. Returns [(rule in use, adopted count)] per seed."""
    D = len(seeds); rngs = [np.random.default_rng(s) for s in seeds]; nt = len(theta)
    cur = [theta.copy() for _ in seeds]; x = [theta.copy() for _ in seeds]; m, v = np.zeros((D, nt)), np.zeros((D, nt)); adopted = [0] * D
    cmp = np.array([[700_000 + 10 * s + k for k in range(4)] for s in seeds]); cur_score = food_rate([theta] * D, ns, dead, cmp, secs, stiff).mean(1)
    for g in range(gens):
        eps = [r.standard_normal((pop // 2, nt)) for r in rngs]; cand = np.concatenate([np.concatenate([x[k] + sigma * eps[k], x[k] - sigma * eps[k]]) for k in range(D)])
        sd = np.repeat(np.array([[800_000 + 1000 * s + 2 * g, 800_000 + 1000 * s + 2 * g + 1] for s in seeds]), pop, 0)
        F = food_rate(cand, ns, dead, sd, secs, stiff).mean(1).reshape(D, pop)
        for k in range(D):
            rk = np.empty(pop); rk[np.argsort(F[k])] = np.arange(pop); rk = rk / (pop - 1) - 0.5
            gr = (rk[:pop // 2] - rk[pop // 2:]) @ eps[k] / (pop * sigma); m[k] = 0.9 * m[k] + 0.1 * gr; v[k] = 0.999 * v[k] + 0.001 * gr * gr
            x[k] = x[k] + lr * (m[k] / (1 - 0.9 ** (g + 1))) / (np.sqrt(v[k] / (1 - 0.999 ** (g + 1))) + 1e-8)
        if (g + 1) % 10 == 0:
            sc = food_rate(x, ns, dead, cmp, secs, stiff).mean(1)
            for k in range(D):
                if sc[k] > cur_score[k]: cur[k], cur_score[k], adopted[k] = x[k].copy(), sc[k], adopted[k] + 1
    return list(zip(cur, adopted))


def dream(theta, ns, dead, stiff, seed, gens, pop, secs, sigma=0.05, lr=0.03):
    """ES on the imagined body; returns the rule in use at the end (the original unless a dreamed rule won a comparison)."""
    rng = np.random.default_rng(seed); cur = theta.copy(); x = theta.copy(); nt = len(theta); m, v = np.zeros(nt), np.zeros(nt)
    cmp_seeds = [700_000 + 10 * seed + k for k in range(4)]; cur_score = food_rate([cur], ns, dead, cmp_seeds, secs, stiff).mean(); adopted = 0
    for g in range(gens):
        eps = rng.standard_normal((pop // 2, nt)); cand = np.concatenate([x + sigma * eps, x - sigma * eps])
        F = food_rate(cand, ns, dead, [800_000 + 1000 * seed + 2 * g, 800_000 + 1000 * seed + 2 * g + 1], secs, stiff).mean(1)
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        gr = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = 0.9 * m + 0.1 * gr; v = 0.999 * v + 0.001 * gr * gr
        x = x + lr * (m / (1 - 0.9 ** (g + 1))) / (np.sqrt(v / (1 - 0.999 ** (g + 1))) + 1e-8)
        if (g + 1) % 10 == 0:
            sc = food_rate([x], ns, dead, cmp_seeds, secs, stiff).mean()
            if sc > cur_score: cur, cur_score, adopted = x.copy(), sc, adopted + 1
    return cur, adopted


def main():
    rule = E('RULE'); z = np.load(f'{HERE}/runs/{rule}.npz', allow_pickle=True); theta0, stiff = z['theta'], bool(z['stiff'])
    nd, nf, gens, pop, dsecs, tsecs = int(E('DREAMERS', '5')), int(E('FOODSEEDS', '20')), int(E('DGENS', '40')), int(E('POP', '32')), float(E('DREAM_S', '20')), float(E('TEST_S', '60'))
    rows = [q for q in E('ROWS', '').split(';') if q] or list(BODIES) + ['restore']
    test_seeds = list(range(900_000, 900_000 + nf)); out = dict(rule=rule, dreamers=nd, food_seeds=nf, dream_gens=gens, pop=pop, dream_secs=dsecs, test_secs=tsecs,
                                                               device=str(dev), rows={}); t0 = time.time()
    for row in rows:
        ns, dead = BODIES['6 legs, 1 lost'] if row == 'restore' else BODIES[row]
        base = food_rate([theta0], ns, dead, test_seeds, tsecs, stiff)[0]; res = dict(trained=dict(mean=float(base.mean()), each=base.tolist()), dreamers=[])
        dr = dream_all(theta0, ns, dead, stiff, list(range(1, nd + 1)), gens, pop, dsecs)
        sc = food_rate([q[0] for q in dr], ns, dead, test_seeds, tsecs, stiff)
        hs = food_rate([q[0] for q in dr], 3, (), test_seeds, tsecs, stiff) if row == 'restore' else None
        for d_, (th, ad) in enumerate(dr):
            rec = dict(seed=d_ + 1, adopted=ad, mean=float(sc[d_].mean()))
            if row == 'restore': rec['healthy_with_dreamed_rule'] = float(hs[d_].mean())     # the leg comes back: healthy 6-leg body
            res['dreamers'].append(rec)
        if row == 'restore':                                                         # per-body memory: the healthy body's rule is the original
            res['healthy_with_original_rule_from_memory'] = float(food_rate([theta0], 3, (), test_seeds, tsecs, stiff)[0].mean())
        out['rows'][row] = res
        print(f"{row:30s} trained {res['trained']['mean']:5.1f}/min | dreamed " + ', '.join(f"{q['mean']:.1f}" for q in res['dreamers']) +
              (f" | restored leg: memory {res['healthy_with_original_rule_from_memory']:.1f}, dreamed rule on healthy " + ', '.join(f"{q['healthy_with_dreamed_rule']:.1f}" for q in res['dreamers']) if row == 'restore' else '') +
              f"  ({time.time() - t0:.0f}s)", flush=True)
    json.dump(out, open(f"{HERE}/results/dream_{rule}{E('TAG', '')}.json", 'w'), indent=1)


if __name__ == '__main__':
    main()
