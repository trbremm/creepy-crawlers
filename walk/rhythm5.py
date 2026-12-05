"""Moiré / vernier copies of the pitch sheet (owner: "Could the moire principle be used here to design? Overlapping copy of the volumes with slight
shifts in each direction" -> "Yes, if our learnings on moire don't disencourage that", LOG 2026-12-05).
Lessons taken from the project's earlier moiré work: overlaying independently trained volumes gave no useful interference (Life, offset sweep), and
summing several events into the same phasors blurred them (lattice v1); copies that SHARE one rule, stand SIDE BY SIDE and are trained TOGETHER
through one read-out are what composed. So: vernier copies of one sheet, same rule, side by side, joint read-out.
  python rhythm5.py data            busy-world recordings (30 m/s sound, pitch): every source's heard pitch and loudness per ear, step by step; own
                                    motion; the mate's Doppler pitch shift     -> runs/rhythm5_data.npz  (any band grid is drawn from these afterwards)
  ARM=vernier SEED=1 python rhythm5.py   train (ARM coarse | fine | vernier)   -> runs/rhythm5_<arm>_<seed>.pt, results/rhythm5_<arm>_<seed>.json
  python rhythm5.py probe           what each unit's state says about the Doppler slide: a linear read-out (ridge) of the mate's pitch shift and of
                                    its sign (closing in / moving away), fitted on frozen states   -> results/rhythm5_probe.json
Arms (all without the motion input, so the probe measures what HEARING ALONE reveals; receptor tuning width 0.15 octave in every grid):
  coarse   one sheet on 12 bands (spacing 0.218 octave; as rhythm4)
  fine     one sheet on 36 bands (spacing 0.069): the "just more cells" control
  vernier  three side-by-side copies on grids of 12 / 13 / 14 bands (spacings 0.218 / 0.198 / 0.182, all centred on 0): 39 bands, beating
           against each other like vernier scales. ONE shared cell rule for all copies; each copy has its own read-out over delays and a pitch bias.
The sheet cell is rhythm4's (inputs: its band now / d steps ago / product / neighbouring bands d ago; leaky accumulator), 36 delays (0.72 s)."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
os.environ.setdefault('SOUNDC', '30'); os.environ.setdefault('PITCH', '1')
import skills as S
torch.set_num_threads(2)
E = os.environ.get
LB, HID, D, BW, NS = 36, 8, 2, 0.15, 6
GRIDS = dict(coarse=[np.linspace(-1.2, 1.2, 12)], fine=[np.linspace(-1.2, 1.2, 36)],
             vernier=[np.arange(-(n - 1) / 2, (n + 1) / 2) * sp for n, sp in ((12, 0.218), (13, 0.198), (14, 0.182))])


def record(episodes=1000, seed0=970_000):
    rng = np.random.default_rng(5); brains = [(S.Brain(int(z['H'])), z['theta']) for z in (np.load(f'{HERE}/runs/skill_listen_{s}_cur.npz') for s in (1, 2, 3))]
    SRC, M, SH = [], [], []
    for e in range(episodes):
        rec = []
        def hook(w, a):
            row = np.full((NS, 3), np.nan, np.float32); row[:, 1:] = 0
            for k, (p, ld) in enumerate(w['ear_srcs'][:NS]): row[k] = (p, ld[0], ld[1])
            rec.append((row, w['self_v'] / 5.0, w['self_w'] / 2.0, w['mate_shift'])); return a
        S.EAR_FILTER = hook; L = float(rng.uniform(0, 3)); k = e % 4; b, th = brains[k % 3]
        S.run(b, th, 'listen', seed0 + e, noise=L, **(dict(policy='straight') if k == 3 else {})); S.EAR_FILTER = None
        src = np.array([q[0] for q in rec]); mv = np.array([[q[1], q[2]] for q in rec]); sh = np.array([q[3] for q in rec]); n = len(rec)
        if n < 300: src = np.concatenate([src, np.tile(src[-1:] * 0 + np.array([np.nan, 0, 0], np.float32), (300 - n, 1, 1))]); mv = np.pad(mv, ((0, 300 - n), (0, 0))); sh = np.pad(sh, (0, 300 - n))
        SRC.append(src); M.append(mv); SH.append(sh)
        if e % 250 == 0: print(f'recorded {e} episodes', flush=True)
    np.savez_compressed(f'{HERE}/runs/rhythm5_data.npz', SRC=np.array(SRC, np.float32), M=np.array(M, np.float32), SH=np.array(SH, np.float32)); print('episodes', len(SRC), flush=True)


def render(src, grid, ear, mate_only=False):   # src: E, T, NS, 3 -> E, T, len(grid)
    p, ld = src[..., 0], src[..., 1 + ear]
    if mate_only: p, ld = p[..., :1], ld[..., :1]
    resp = np.where(np.isnan(p)[..., None], 1.0, np.exp(-0.5 * ((grid[None, None, None, :] - np.nan_to_num(p)[..., None]) / BW) ** 2))   # clicks broadband
    return (ld[..., None] * resp).max(2).astype(np.float32)


class Copies(nn.Module):
    def __init__(s, grids):
        super().__init__(); s.nb = [len(g) for g in grids]
        s.W1 = nn.Parameter(torch.randn(4, HID) * 0.5); s.b1 = nn.Parameter(torch.zeros(HID)); s.W2 = nn.Parameter(torch.randn(HID, D) * 0.3); s.lk = nn.Parameter(torch.tensor(1.0))
        s.ro = nn.ParameterList([nn.Parameter(torch.randn(LB, D) * 0.1) for _ in grids]); s.bb = nn.ParameterList([nn.Parameter(torch.zeros(n)) for n in s.nb]); s.rb = nn.Parameter(torch.tensor(0.0))
    def init(s, B): return [[torch.zeros(B, LB, n), torch.zeros(B, n, LB, D)] for n in s.nb]
    def step(s, xs, st):   # xs: list of B, nb_k -> (gates per copy, new state, pooled states per copy)
        gs, new, pooled = [], [], []
        for k, (x, (hist, acc)) in enumerate(zip(xs, st)):
            B, n = x.shape; hist = torch.cat([x[:, None, :], hist[:, :-1]], 1); past = hist.transpose(1, 2); now = x[:, :, None].expand(B, n, LB)
            nb = torch.cat([past[:, :1] * 0, past[:, :-1]], 1) + torch.cat([past[:, 1:], past[:, :1] * 0], 1)
            c = torch.tanh(torch.stack([now, past, now * past, nb], 3) @ s.W1 + s.b1) @ s.W2; acc = torch.sigmoid(s.lk) * acc + (1 - torch.sigmoid(s.lk)) * c
            gs.append(torch.sigmoid((acc * s.ro[k][None, None]).sum((2, 3)) + s.bb[k] + s.rb)); new.append([hist, acc]); pooled.append(acc.mean(2).reshape(B, -1))
        return gs, new, pooled


def batch(src, idx, ear, grids):
    xs = [torch.tensor(render(src[idx], g, ear)) for g in grids]; ys = [torch.tensor(render(src[idx], g, ear, True)) for g in grids]; return xs, ys


def run_seq(m, xs, keep=False):
    st = m.init(xs[0].shape[0]); gates, pools = [[] for _ in xs], []
    for t in range(xs[0].shape[1]):
        gs, st, pl = m.step([x[:, t] for x in xs], st)
        for k, g in enumerate(gs): gates[k].append(g)
        if keep: pools.append(torch.cat(pl, 1))
    return [torch.stack(g, 1) for g in gates], (torch.stack(pools, 1) if keep else None)


def separation(gs, xs, ys):
    num = den = 0.0; a = b = 0
    for g, x, y in zip(gs, xs, ys):
        mate = (y > 0.05) & ((x - y).abs() < 1e-6); dec = (x > 0.05) & (y < 1e-6); num += float(g[mate].sum()); a += int(mate.sum()); den += float(g[dec].sum()); b += int(dec.sum())
    return num / max(a, 1) - den / max(b, 1)


def train():
    arm, seed, steps = E('ARM', 'vernier'), int(E('SEED', '1')), int(E('STEPS', '1000')); name = f'rhythm5_{arm}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    z = np.load(f'{HERE}/runs/rhythm5_data.npz'); src = z['SRC']; n = len(src); te = np.arange(n) % 10 == 0; tr = np.nonzero(~te)[0]; tei = np.nonzero(te)[0][:60]
    grids = GRIDS[arm]; torch.manual_seed(seed); np.random.seed(seed); m = Copies(grids); npar = sum(p.numel() for p in m.parameters())
    opt = torch.optim.Adam(m.parameters(), lr=1e-2); t0 = time.time(); hist = []
    print(json.dumps(dict(arm=arm, seed=seed, steps=steps, nparams=npar, bands=sum(len(g) for g in grids))), flush=True)
    for it in range(steps + 1):
        if it % 200 == 0:
            xs, ys = batch(src, tei, it // 200 % 2, grids)
            with torch.no_grad(): gs, _ = run_seq(m, xs)
            ev = dict(step=it, mse=float(sum(((g * x - y) ** 2).mean() for g, x, y in zip(gs, xs, ys)) / len(xs)), sep=separation(gs, xs, ys)); hist.append(ev)
            print(f"step {it:5d}  mse {ev['mse']:.5f}  separation {ev['sep']:+.3f}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        idx = np.random.choice(tr, 16); xs, ys = batch(src, idx, np.random.randint(2), grids); gs, _ = run_seq(m, xs)
        loss = sum(((g * x - y) ** 2).mean() for g, x, y in zip(gs, xs, ys)) / len(xs); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), arm=arm), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(arm=arm, seed=seed, steps=steps, nparams=npar, bands=sum(len(g) for g in grids)), history=hist, test=hist[-1], seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: separation {hist[-1]['sep']:+.3f}  mse {hist[-1]['mse']:.5f}  {npar} numbers, {sum(len(g) for g in grids)} bands", flush=True)


def ridge(F, y, lam=1.0):
    F = np.concatenate([F, np.ones((len(F), 1))], 1); return np.linalg.solve(F.T @ F + lam * np.eye(F.shape[1]), F.T @ y)


def probe():
    """Linear read-outs fitted on frozen states (first 60% of held-out episodes) and scored on the rest: the mate's heard pitch shift (R^2) and its
    sign, closing in vs moving away (accuracy on steps with |shift| > 0.03 octave). Only steps after 1 s, where the mate is audible on this ear.
    Reference: the same read-outs on the raw bands of the coarse and fine grids (no unit at all)."""
    z = np.load(f'{HERE}/runs/rhythm5_data.npz'); src, SH = z['SRC'], z['SH']; te = np.nonzero(np.arange(len(src)) % 10 == 0)[0][:80]; out = {}
    def score(F, y, mask):
        F, y = F[mask], y[mask]; k = int(0.6 * len(F)); w = ridge(F[:k], y[:k]); p = np.concatenate([F[k:], np.ones((len(F) - k, 1))], 1) @ w
        r2 = 1 - ((p - y[k:]) ** 2).mean() / y[k:].var(); big = np.abs(y[k:]) > 0.03; acc = float((np.sign(p[big]) == np.sign(y[k:][big])).mean()); return float(r2), acc
    y = SH[te][:, 50:].reshape(-1); audible = render(src[te], np.array([0.0]), 0, True)[:, 50:, 0].reshape(-1) > 0.02
    # time-smoothed raw bands as the no-unit reference (a 0.72 s window, like the units' delays)
    for g_name in ('coarse', 'fine'):
        X = render(src[te], GRIDS[g_name][0], 0); Xs = np.stack([X[:, max(0, t - LB):t + 1].mean(1) for t in range(X.shape[1])], 1)
        out[f'raw_{g_name}'] = dict(zip(('r2', 'sign_acc'), score(Xs[:, 50:].reshape(-1, X.shape[2]), y, audible))); print(f"raw bands {g_name}: R2 {out[f'raw_{g_name}']['r2']:.3f}  sign {out[f'raw_{g_name}']['sign_acc']:.2f}", flush=True)
    for arm in ('coarse', 'fine', 'vernier'):
        for seed in (1, 2, 3):
            if not os.path.exists(f'{HERE}/runs/rhythm5_{arm}_{seed}.pt'): continue
            m = Copies(GRIDS[arm]); m.load_state_dict(torch.load(f'{HERE}/runs/rhythm5_{arm}_{seed}.pt', weights_only=False)['state']); xs = [torch.tensor(render(src[te], g, 0)) for g in GRIDS[arm]]
            with torch.no_grad(): _, P = run_seq(m, xs, keep=True)
            F = P.numpy()[:, 50:].reshape(-1, P.shape[2]); out[f'{arm}_{seed}'] = dict(zip(('r2', 'sign_acc'), score(F, y, audible)), features=int(P.shape[2]))
            print(f"{arm} {seed}: R2 {out[f'{arm}_{seed}']['r2']:.3f}  sign {out[f'{arm}_{seed}']['sign_acc']:.2f}  ({P.shape[2]} features)", flush=True)
    json.dump(out, open(f'{HERE}/results/rhythm5_probe.json', 'w'), indent=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'data': record()
    elif a and a[0] == 'probe': probe()
    else: train()
