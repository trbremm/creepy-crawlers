"""Arithmetic between volumes. All volumes are fine-tuned from one shared base on families of known Life patterns;
each family's 'task vector' is (fine-tuned weights - base weights). We add, average and subtract task vectors and test
the results on the full Life rule (random soups), on each family, and by reading out the learned rule table."""
import sys, json, itertools
import numpy as np, torch, torch.nn.functional as Fn
from ca import Vol, ca_step, boards, RULES
torch.set_num_threads(1)
H = 16
P = {  # (row, col) cells
    'block': [(0, 0), (0, 1), (1, 0), (1, 1)], 'beehive': [(0, 1), (0, 2), (1, 0), (1, 3), (2, 1), (2, 2)],
    'loaf': [(0, 1), (0, 2), (1, 0), (1, 3), (2, 1), (2, 3), (3, 2)], 'boat': [(0, 0), (0, 1), (1, 0), (1, 2), (2, 1)],
    'tub': [(0, 1), (1, 0), (1, 2), (2, 1)], 'pond': [(0, 1), (0, 2), (1, 0), (1, 3), (2, 0), (2, 3), (3, 1), (3, 2)],
    'blinker': [(1, 0), (1, 1), (1, 2)], 'toad': [(1, 1), (1, 2), (1, 3), (2, 0), (2, 1), (2, 2)],
    'beacon': [(0, 0), (0, 1), (1, 0), (1, 1), (2, 2), (2, 3), (3, 2), (3, 3)],
    'glider': [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)], 'lwss': [(0, 1), (0, 4), (1, 0), (2, 0), (2, 4), (3, 0), (3, 1), (3, 2), (3, 3)],
}
FAM = {'still': ['block', 'beehive', 'loaf', 'boat', 'tub', 'pond'], 'osc': ['blinker', 'toad', 'beacon'], 'ship': ['glider', 'lwss']}


def _pat_slow(name, rot, flip, phase):
    # 12x12 canvas: the old 6x6 torus was too small for the LWSS (it wrapped into itself for phases 1-3)
    a = np.zeros((12, 12), np.uint8)
    for r, c in P[name]: a[r + 4, c + 4] = 1
    a = np.rot90(a, rot)
    if flip: a = a[:, ::-1]
    for _ in range(phase): a = ca_step(np.ascontiguousarray(a)[None], 'life')[0]  # random phase
    rs, cs = np.nonzero(a); return a[rs.min():rs.max() + 1, cs.min():cs.max() + 1]


# All 4 rotations x 2 flips x 4 phases precomputed once (same distribution as drawing them each time, ~10x faster).
_VAR = {n: [_pat_slow(n, r, f, ph) for r in range(4) for f in (0, 1) for ph in range(4)] for n in P}


def pat(name, rng):
    return _VAR[name][rng.integers(32)]


def family_boards(fam, n, rng):
    X = np.zeros((n, H, H), np.uint8)
    names = sum((FAM[f] for f in fam), []) if isinstance(fam, (list, tuple)) else FAM[fam]
    for i in range(n):
        occ = np.zeros((H, H), bool)
        for _ in range(rng.integers(2, 6)):
            p = pat(names[rng.integers(len(names))], rng); h, w = p.shape
            for _try in range(20):
                r, c = rng.integers(H), rng.integers(H)
                rr, cc = (np.arange(r - 2, r + h + 2) % H)[:, None], (np.arange(c - 2, c + w + 2) % H)[None]
                if not occ[rr, cc].any():
                    X[i][(np.arange(r, r + h) % H)[:, None], (np.arange(c, c + w) % H)[None]] |= p
                    occ[rr, cc] = True; break
    return X, ca_step(X, 'life')


def coverage(fam, rng):
    X, Y = family_boards(fam, 400, rng)
    n = sum(np.roll(np.roll(X, i, 1), j, 2) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))
    return [[int(((X == s) & (n == k)).sum()) for k in range(9)] for s in (0, 1)]


def base(kind):
    torch.manual_seed(0); m = Vol('tied', H)
    if kind == 'counter':
        sd = torch.load('runs/counter_0.pt'); sd['wo'] = m.wo.detach().clone(); sd['bo'] = torch.zeros(1); m.load_state_dict(sd)
    return m


def finetune(kind, fam, steps=2000, seed=0):
    m = base(kind); opt = torch.optim.Adam(m.parameters(), 2e-3); rng = np.random.default_rng(seed)
    for it in range(steps):
        X, Y = boards(rng, 64, H, 'life') if fam == 'soup' else family_boards(fam, 64, rng)
        loss = Fn.binary_cross_entropy_with_logits(m(torch.tensor(X, dtype=torch.float32)), torch.tensor(Y, dtype=torch.float32))
        opt.zero_grad(); loss.backward(); opt.step()
    return {k: v.detach().clone() for k, v in m.state_dict().items()}


@torch.no_grad()
def score(sd):
    m = Vol('tied', H); m.load_state_dict(sd); out = {}
    rng = np.random.default_rng(777)
    X, Y = boards(rng, 256, H, 'life'); Pr = (m(torch.tensor(X, dtype=torch.float32)) > 0).numpy()
    out['soup'] = float((Pr != Y).mean())
    n = sum(np.roll(np.roll(X, i, 1), j, 2) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))
    tab = [[None if ((X == s) & (n == k)).sum() < 20 else round(float(Pr[(X == s) & (n == k)].mean()), 2) for k in range(9)] for s in (0, 1)]
    out['table'] = tab
    Bn, Sv = RULES['life']
    out['wrong_entries'] = [f"{'B' if s == 0 else 'S'}{k}" for s, S in ((0, Bn), (1, Sv)) for k in range(9) if tab[s][k] is not None and abs(tab[s][k] - (k in S)) > 0.5]
    for f in FAM:
        X, Y = family_boards(f, 256, np.random.default_rng(888)); Pr = (m(torch.tensor(X, dtype=torch.float32)) > 0).numpy()
        out[f] = float((Pr != Y).mean())
    return out


def comb(b, taus, coefs):
    return {k: b[k] + sum(c * t[k] for c, t in zip(coefs, taus)) for k in b}


if __name__ == '__main__':
    kind = sys.argv[1]; res = {}
    if kind == 'coverage':
        for f in FAM: print(f, coverage(f, np.random.default_rng(1)))
        sys.exit()
    b = base(kind).state_dict(); b = {k: v.detach().clone() for k, v in b.items()}
    res['base'] = score(b)
    ft = {f: finetune(kind, f) for f in ['still', 'osc', 'ship', 'soup']}
    ft['joint'] = finetune(kind, ['still', 'osc', 'ship'])
    tau = {f: {k: ft[f][k] - b[k] for k in b} for f in ft}
    for f in ft: res[f'trained:{f}'] = score(ft[f])
    fams = ['still', 'osc', 'ship']
    for r in (2, 3):
        for S in itertools.combinations(fams, r):
            res['sum:' + '+'.join(S)] = score(comb(b, [tau[f] for f in S], [1.0] * r))
            res['avg:' + '+'.join(S)] = score(comb(b, [tau[f] for f in S], [1.0 / r] * r))
    for lam in (0.5, 1.0):  # subtraction: remove a family's vector from the soup-trained volume
        for f in fams: res[f'soup-{lam}*{f}'] = score(comb(b, [tau['soup'], tau[f]], [1.0, -lam]))
    torch.save(dict(base=b, ft=ft), f'runs/volarith_{kind}.pt')
    print(json.dumps(res), flush=True)
