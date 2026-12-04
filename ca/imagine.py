"""Imagine Life patterns by running a trained volume backwards.
A relaxed start board (sigmoid of free logits, alive only inside a central WxW window of the 16x16 torus) is pushed through
the trained model for N steps, then must satisfy a target property for the following steps:
  still  : board(t+1) = board(t)
  p2     : board(t+2) = board(t), board(t+1) != board(t)       (period-2 oscillator)
  shipd  : board(t+4) = board(t) shifted one cell diagonally   (glider-like spaceship)
  shipo  : board(t+4) = board(t) shifted two cells sideways     (c/2 orthogonal spaceship, LWSS-like)
The board is searched by gradient-guided cell flips through the frozen model (see design()), then checked:
  model_ok : the property holds when the model itself is run on the binary board (16x16 torus)
  real_ok  : the property holds in real Life on a 64x64 empty board (no wrap-around to lean on)
Control: random search with the same number of real-Life board evaluations (restarts x iterations), boards in the same window.
Usage: python imagine.py MODEL_PATH TAG [targets] [Ns]      e.g. python imagine.py runs/hlschool_scratch_1.pt s1
Env: B (restarts, 128), IT (flip proposals per chain, 2000), BLIND (1: also the unguided-flip control), W (window, 8), SEED (0), RAND (1: also run the random-search control)."""
import sys, os, json, time
import numpy as np, torch
from ca import Vol, ca_step
torch.set_num_threads(1)

H, BIG = 16, 64
SHIFT = {'shipd': (1, 1), 'shipo': (0, 2)}
PER = {'still': 1, 'p2': 2, 'shipd': 4, 'shipo': 4}


def life(b, n=1):
    for _ in range(n): b = ca_step(b, 'life')
    return b


TAU = 4.0  # temperature of the soft model steps used only for gradients


def seq_loss(m, b, target, N, kmin, hard):
    """b (B,H,W) float boards. hard: model steps thresholded, so the loss counts wrong cells exactly (in the model's world);
    soft: sigmoid(logits / TAU) steps, used to get gradients."""
    step = (lambda s: (m(s) > 0).float()) if hard else (lambda s: torch.sigmoid(m(s) / TAU))
    s = b
    for _ in range(N): s = step(s)
    sN, seq = s, [s]
    for _ in range(PER[target]): s = step(s); seq.append(s)
    if target == 'still': L = (seq[1] - sN).abs().sum((1, 2))
    elif target == 'p2': L = (seq[2] - sN).abs().sum((1, 2)) + torch.relu(3 - (seq[1] - sN).abs().sum((1, 2)))
    else: L = (seq[4] - torch.roll(sN, SHIFT[target], (1, 2))).abs().sum((1, 2))
    return L + torch.relu(kmin - b.sum((1, 2))) + 2 * torch.relu(3 - sN.sum((1, 2)))


def prop(b, target, step):
    """b: (n,h,w) binary boards; step: function advancing one step. True where the property holds."""
    alive = b.sum((1, 2)) >= 3
    if target == 'still': return alive & (step(b) == b).all((1, 2))
    if target == 'p2':
        b1 = step(b); return alive & (step(b1) == b).all((1, 2)) & (b1 != b).any((1, 2))
    b4 = b
    for _ in range(4): b4 = step(b4)
    return alive & (b4 == np.roll(b, SHIFT[target], (1, 2))).all((1, 2))


def embed(b, W):
    """Window of 16x16 boards -> centre of 64x64 empty boards."""
    o = (H - W) // 2; c = (BIG - W) // 2
    out = np.zeros((b.shape[0], BIG, BIG), np.uint8); out[:, c:c + W, c:c + W] = b[:, o:o + W, o:o + W]; return out


def canon(a):
    """Canonical key of a pattern crop under the 8 symmetries."""
    rs, cs = np.nonzero(a)
    if not len(rs): return ''
    a = a[rs.min():rs.max() + 1, cs.min():cs.max() + 1]; keys = []
    for k in range(4):
        r = np.rot90(a, k)
        for f in (r, r[:, ::-1]): keys.append(f'{f.shape[0]}x{f.shape[1]}:' + ''.join(map(str, f.ravel())))
    return min(keys)


def known():
    from volarith import P
    names = {}
    for n, cells in P.items():
        a = np.zeros((1, 12, 12), np.uint8)
        for r, c in cells: a[0, r + 4, c + 4] = 1
        for _ in range(4): names.setdefault(canon(a[0]), n); a = life(a)
    return names


def check(start, target, N, W, model):
    """start: (n,16,16) binary. Returns model_ok, real_ok arrays and the canonical keys of real-Life results."""
    def mstep(b):
        with torch.no_grad(): return (model(torch.tensor(b, dtype=torch.float32)) > 0).numpy().astype(np.uint8)
    model_ok = None
    if model is not None:
        bm = start
        for _ in range(N): bm = mstep(bm)
        model_ok = prop(bm, target, mstep)
    br = life(embed(start, W), N); real_ok = prop(br, target, life)
    return model_ok, real_ok, [canon(x) if ok else None for x, ok in zip(br, real_ok)]


def design(model, target, N, B, IT, W, seed, guided=True, T=0.3, p0=0.15):
    """Gradient-guided cell flips (Grathwohl et al. 2021, 'Gibbs with gradients'): the board stays binary, the gradient of the
    soft loss through the model estimates how much flipping each cell would change the loss, a flip is sampled from those
    estimates and kept if the exact (thresholded) model loss does not get worse (Metropolis at temperature T).
    guided=False: the same chain with uniformly random flips (control: does the model's gradient help?)."""
    rng = np.random.default_rng(seed); g = torch.Generator().manual_seed(seed)
    mask = torch.zeros(H, H); o = (H - W) // 2; mask[o:o + W, o:o + W] = 1
    b = (torch.rand(B, H, H, generator=g) < p0).float() * mask
    kmin = torch.tensor(rng.integers(3, 13, B), dtype=torch.float32); ar = torch.arange(B)
    with torch.no_grad(): cur = seq_loss(model, b, target, N, kmin, True)
    for it in range(IT):
        if guided:
            x = b.clone().requires_grad_(True); seq_loss(model, x, target, N, kmin, False).sum().backward()
            logits = (-(x.grad * (1 - 2 * b)) / T).masked_fill(mask == 0, -1e9).view(B, -1)
        else:
            logits = torch.zeros(H, H).masked_fill(mask == 0, -1e9).view(1, -1).expand(B, -1)
        idx = torch.multinomial(torch.softmax(logits, 1), 1, generator=g)[:, 0]
        nb = b.view(B, -1).clone(); nb[ar, idx] = 1 - nb[ar, idx]; nb = nb.view(B, H, H)
        with torch.no_grad(): new = seq_loss(model, nb, target, N, kmin, True)
        acc = (new <= cur) | (torch.rand(B, generator=g) < torch.exp(-(new - cur) / T))
        b = torch.where(acc[:, None, None], nb, b); cur = torch.where(acc, new, cur)
    return b.numpy().astype(np.uint8), cur.numpy()


def random_search(target, N, n, W, seed, chunk=4096):
    rng = np.random.default_rng(10_000 + seed); hits, keys, done = 0, [], 0
    while done < n:
        k = min(chunk, n - done); p = rng.uniform(0.15, 0.6, (k, 1, 1))
        b = np.zeros((k, H, H), np.uint8); o = (H - W) // 2
        b[:, o:o + W, o:o + W] = rng.random((k, W, W)) < p
        _, ok, ks = check(b, target, N, W, None); hits += int(ok.sum()); keys += [x for x in ks if x]; done += k
    return hits, keys


if __name__ == '__main__':
    path, tag = sys.argv[1], sys.argv[2]
    targets = sys.argv[3].split(',') if len(sys.argv) > 3 else ['still', 'p2', 'shipd', 'shipo']
    Ns = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else [0, 4]
    B, IT, W, SEED = int(os.environ.get('B', 128)), int(os.environ.get('IT', 2000)), int(os.environ.get('W', 8)), int(os.environ.get('SEED', 0))
    RAND = int(os.environ.get('RAND', 1)); BLIND = int(os.environ.get('BLIND', 1))
    m = Vol('tied', H); m.load_state_dict(torch.load(path))
    for p in m.parameters(): p.requires_grad_(False)
    names = known(); res = dict(model=path, tag=tag, B=B, IT=IT, W=W, seed=SEED, runs=[])
    os.makedirs('results/imagine', exist_ok=True)
    for target in targets:
        for N in Ns:
            t0 = time.time(); start, L = design(m, target, N, B, IT, W, SEED)
            mok, rok, keys = check(start, target, N, W, m)
            uniq = sorted(set(k for k in keys if k))
            r = dict(target=target, N=N, model_ok=int(mok.sum()), real_ok=int(rok.sum()), both=int((mok & rok).sum()),
                     model_only=int((mok & ~rok).sum()), real_only=int((~mok & rok).sum()), distinct_real=len(uniq),
                     named={names.get(k, f'other_{k.split(":")[1].count("1")}cells_{k.split(":")[0]}'): keys.count(k) for k in uniq},
                     secs=round(time.time() - t0))
            np.save(f'results/imagine/{tag}_{target}_N{N}_starts.npy', start)
            np.save(f'results/imagine/{tag}_{target}_N{N}_flags.npy', np.stack([mok, rok]))
            if BLIND:
                sb, _ = design(m, target, N, B, IT, W, SEED, guided=False); bm_, br_, bk = check(sb, target, N, W, m)
                r.update(blind_model_ok=int(bm_.sum()), blind_real_ok=int(br_.sum()), blind_distinct=len(set(k for k in bk if k)))
            if RAND:
                hits, rkeys = random_search(target, N, B * IT, W, SEED)
                ru = sorted(set(rkeys))
                r.update(rand_boards=B * IT, rand_real_ok=hits, rand_distinct=len(ru),
                         rand_named={names.get(k, f'other_{k.split(":")[1].count("1")}cells_{k.split(":")[0]}'): rkeys.count(k) for k in ru[:30]},
                         new_vs_random=len(set(uniq) - set(ru)))
            res['runs'].append(r); print(json.dumps(r), flush=True)
    f = f'results/imagine/imagine_{tag}.json'
    if os.path.exists(f): f = f.replace('.json', f'_{int(time.time())}.json')
    json.dump(res, open(f, 'w'), indent=1)
