"""HighLife school: can a curriculum break the HighLife trap (volumes learn plain Life and ignore 'born with 6')?
Usage: python hlschool.py COND SEED      COND: scratch | school
scratch: normal HighLife soups (ca.boards) for all steps.
school:  enriched boards (dead cells with exactly 6 live neighbours planted) for steps [0, A);
         enriched share falls linearly to 0 over [A, B); normal soups only for [B, steps).
Env: STEPS (4000), A (1000), B (3000), SITES (30 planted sites per enriched board).
Writes results/hlschool_<cond>_<seed>.json and runs/hlschool_<cond>_<seed>.pt"""
import sys, os, json, time
import numpy as np, torch, torch.nn.functional as Fn
from ca import Vol, boards, ca_step, evaluate, transfer, nparams
torch.set_num_threads(1)

KS = tuple(int(x) for x in os.environ.get('KS', '6').split(','))  # neighbour counts planted (contrast school: 5,6,7)
OFF = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0)]


def counts(X): return sum(np.roll(np.roll(X, i, 1), j, 2) for i, j in OFF)


def enrich(rng, n, H, sites, ks=(6,)):
    """Normal boards, then plant `sites` spots per board: centre dead, exactly 6 of its 8 neighbours alive.
    Labels are recomputed by the true HighLife step, so overlaps between plants are harmless."""
    X, _ = boards(rng, n, H, 'highlife'); X = X.copy()
    bi = np.repeat(np.arange(n), sites); r = rng.integers(0, H, bi.size); c = rng.integers(0, H, bi.size)
    kk = rng.choice(np.array(ks), bi.size)[:, None]
    alive = np.argsort(rng.random((bi.size, 8)), 1) < kk  # exactly kk of 8 neighbours alive
    for k, (i, j) in enumerate(OFF):
        X[bi, (r + i) % H, (c + j) % H] = alive[:, k]
    X[bi, r, c] = 0
    return X, ca_step(X, 'highlife')


def enrich_share(cond, it, A, B):
    if cond == 'scratch': return 0.0
    if it < A: return 1.0
    if it < B: return 1.0 - (it - A) / (B - A)
    return 0.0


@torch.no_grad()
def probe(m, Xe, Ye, ne):
    P = (m(torch.tensor(Xe, dtype=torch.float32)) > 0).numpy().astype(np.uint8)
    d6 = (Xe == 0) & (ne == 6)
    return dict(born6=float(P[d6].mean()), cell_err=float((P != Ye).mean()), board_ok=float((P == Ye).all((1, 2)).mean()))


def run(cond, seed, steps, A, B, sites, H=16, bs=64):
    rng = np.random.default_rng(seed); torch.manual_seed(seed)
    m = Vol('tied', H); opt = torch.optim.Adam(m.parameters(), 3e-3)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    Xe, Ye = boards(np.random.default_rng(4242), 256, H, 'highlife'); ne = counts(Xe)  # fixed normal-soup probe set
    curve, d6share = {}, []
    for it in range(steps):
        k = int(rng.binomial(bs, enrich_share(cond, it, A, B)))
        parts = ([boards(rng, bs - k, H, 'highlife')] if k < bs else []) + ([enrich(rng, k, H, sites, KS)] if k else [])
        Xa, Ya = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
        if it % 100 == 0: d6share.append(float(((Xa == 0) & (counts(Xa) == 6)).mean()))
        loss = Fn.binary_cross_entropy_with_logits(m(torch.tensor(Xa, dtype=torch.float32)), torch.tensor(Ya, dtype=torch.float32))
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if (it + 1) % 250 == 0:
            curve[it + 1] = probe(m, Xe, Ye, ne); print(it + 1, curve[it + 1], flush=True)
    return m, curve, d6share


if __name__ == '__main__':
    cond, seed = sys.argv[1], int(sys.argv[2])
    steps = int(os.environ.get('STEPS', '4000')); A = int(os.environ.get('A', '1000')); B = int(os.environ.get('B', '3000'))
    sites = int(os.environ.get('SITES', '30'))
    t0 = time.time(); m, curve, d6 = run(cond, seed, steps, A, B, sites)
    r = evaluate(m, 'highlife'); r['big_err'], r['big_ok'] = transfer(m, 'highlife')
    r.update(cond=cond, seed=seed, steps=steps, A=A, B=B, sites=sites, params=nparams(m), secs=round(time.time() - t0),
             born6_final=r['table'][0][6], trap_broken=bool(r['table'][0][6] >= 0.9 and r['board_ok'] >= 0.9),
             curve=curve, d6_share_every100=d6)
    os.makedirs('results', exist_ok=True); os.makedirs('runs', exist_ok=True)
    if steps != 4000: cond = cond + f'{steps // 1000}k'; r['cond'] = cond
    if KS != (6,): cond = cond + 'K' + ''.join(map(str, KS)); r['cond'] = cond; r['ks'] = KS
    torch.save(m.state_dict(), f'runs/hlschool_{cond}_{seed}.pt')
    out = f'results/hlschool_{cond}_{seed}.json'
    if os.path.exists(out): out = out.replace('.json', f'_{int(time.time())}.json')
    json.dump(r, open(out, 'w'), indent=1)
    print(json.dumps({k: r[k] for k in ('cond', 'seed', 'born6_final', 'board_ok', 'cell_err', 'rollout_med', 'trap_broken', 'secs')}), flush=True)
