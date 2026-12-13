"""Depth checks of the Pascal phase-offset lead (verifier claude:ehv4m6). Uses Codex's modes.py unchanged.

  python tree_depth.py   -> tree_depth.json
A  amplitude sweep: analogue leakage for space, time, both; ratio both/space against the closed form 1/3 (small amplitude)
B  offset-angle sweep (linear and tanh), random unknown phase per window, receiver phase error
C  fresh inputs (3 new draws) x 3 twoway checkpoints x 0.5-3x x 5 jittered placements through the shelf counters
D  the tree against two pointwise tanh steps (bypass), on fresh inputs"""
import os, sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'modes'))
import modes as M
from modes import tree, T, pulses, counter_values

def carriers(space, time, phase=None):
    x = np.arange(24) * np.pi / 12; t = np.arange(T) * np.pi / 4
    s = space * np.pi / 2; q = time * np.pi / 2
    return np.stack([np.cos(x) * np.cos(t[:, None]), np.cos(x - s) * np.cos(t[:, None] - q)])

def run(wants, c_send, c_read, nl, prop=tree):
    """wants [N,2] held for T ticks; send on c_send, decode with matched projection on c_read (unit-tone calibrated)"""
    dec = c_read[:, :, ::2]
    scale = np.array([np.mean(prop(c_read[k:k + 1], nl)[0] * dec[k]) for k in range(2)])
    read = lambda r: np.einsum('ntx,ktx->nkt', r, dec) / 12 / scale[None, :, None]
    w = wants[:, :, None, None] * c_send[None]          # [N,2,T,24]
    a = read(prop(w[:, 0], nl))[:, 0]; b = read(prop(w[:, 1], nl))[:, 1]
    solo = np.stack([a, b], 1); pair = read(prop(w.sum(1), nl))
    return pair, solo

def score(pair, solo, y):
    p, s = pair.mean(-1), solo.mean(-1)
    hits = (p[:, 0] - p[:, 1]) * np.sign(y[:, 0] - y[:, 1])
    return dict(leak=float(np.sqrt(np.mean((p - s) ** 2))), error=float(np.sqrt(np.mean((p - y) ** 2))),
                choice=float(np.mean((hits > 0) + .5 * (hits == 0))))

def moments():
    out = {}
    for name, (s, q) in dict(space=(1, 0), time=(0, 1), both=(1, 1)).items():
        x = np.linspace(0, 2 * np.pi, 2400, endpoint=False); t = np.linspace(0, 2 * np.pi, 800, endpoint=False)
        c1 = np.cos(x)[None] * np.cos(t)[:, None]; c2 = np.cos(x - s * np.pi / 2)[None] * np.cos(t - q * np.pi / 2)[:, None]
        out[name] = float(np.mean(c1 ** 2 * c2 ** 2) / np.mean(c1 ** 2))
    return out

def main():
    res = dict(moments=moments())
    rng = np.random.default_rng(2026121300)
    u = rng.uniform(-1, 1, (256, 2))
    ARMS = dict(same=(0, 0), space=(1, 0), time=(0, 1), both=(1, 1))
    # A amplitude sweep
    A = []
    for amp in [.125, .25, .5, 1, 1.5]:
        row = dict(amp=amp)
        for arm, (s, q) in ARMS.items():
            c = carriers(s, q); row[arm] = score(*run(u * amp, c, c, True), u * amp)['leak'] / amp
        row['ratio_both_space'] = row['both'] / row['space']
        A.append(row); print('A', {k: round(v, 4) for k, v in row.items()}, flush=True)
    res['amplitude'] = A
    # B offset angle sweep, linear and tanh; both dims get the same angle in 'both'
    B = []
    for deg in [0, 10, 20, 30, 45, 60, 75, 90]:
        f = deg / 90
        for dims, (s, q) in dict(space=(f, 0), both=(f, f)).items():
            c = carriers(s, q)
            for nl in (False, True):
                sc = score(*run(u, c, c, nl), u); B.append(dict(deg=deg, dims=dims, nonlinear=nl, **sc))
    res['angle'] = B
    for r in B: print('B', r, flush=True)
    # B2 random offset per window, receiver assumes a quarter turn; B3 receiver phase error
    C = []
    cq = carriers(1, 1)
    for nl in (False, True):
        pairs, solos = [], []
        for i in range(len(u)):
            th = rng.uniform(0, 1, 2)
            p, s = run(u[i:i + 1], carriers(*th), cq, nl); pairs.append(p); solos.append(s)
        C.append(dict(control='random_unknown_offset', nonlinear=nl, **score(np.concatenate(pairs), np.concatenate(solos), u)))
        for err in [5, 10, 20, 45]:
            e = err / 90
            # sender uses a quarter turn in both dims; receiver reads B's carrier off by err degrees in both dims
            p, s = run(u, cq, carriers(1 + e, 1 + e), nl)
            C.append(dict(control=f'receiver_error_{err}deg', nonlinear=nl, **score(p, s, u)))
    res['controls'] = C
    for r in C: print('C', r, flush=True)
    # C/D fresh inputs through counters at 0.5-3x, 5 placements, plus bypass
    os.environ['JIT1'] = '1'
    D = []
    for draw in range(3):
        w = np.random.default_rng(777 + draw).uniform(-1, 1, (256, 2))
        for path, prop in [('tree', tree), ('bypass', None)]:
            from sweep import direct
            pr = tree if path == 'tree' else direct
            sig, lab = [], []
            for arm, (s, q) in ARMS.items():
                c = carriers(s, q); p, so = run(w, c, c, True, pr); sig.append(np.stack([p, so])); lab.append(arm)
                D.append(dict(draw=draw, path=path, arm=arm, stage='analog', **score(p, so, w)))
            if path == 'bypass': continue
            x = np.stack(sig); assert abs(x).max() < 4
            ev = pulses(x)
            keys = (ev.astype(np.int64) + 1) @ (3 ** np.arange(T)); ids, back = np.unique(keys, return_inverse=True); back = back.reshape(keys.shape)
            events = ((ids[:, None] // 3 ** np.arange(T)) % 3 - 1).astype(np.int8)
            for m in [.5, 1, 2, 3]:
                for ck in [1, 2, 3]:
                    for pl in range(5):
                        import modes as MM
                        from integrator import Counter
                        cc = Counter(len(events), m=m, seed=5000 + 97 * pl + ck, part=f'twoway_s{ck}', ns=16, start=.5)
                        zero = cc.level().copy()
                        for e in events.T: cc.tick(e > 0, e != 0)
                        counts = (cc.level() - zero) * 16
                        pred = counts[back].mean(-1) * 4 / T          # [arm, pair/solo, N, 2]
                        for i, arm in enumerate(lab):
                            sc = score(pred[i, 0][..., None], pred[i, 1][..., None], w)
                            pe = float(np.sqrt(np.mean((pred[i, 0] - w) ** 2, 0)).max()); pl_ = float(np.sqrt(np.mean((pred[i, 0] - pred[i, 1]) ** 2, 0)).max())
                            D.append(dict(draw=draw, path='tree', arm=arm, stage='relay', density=m, checkpoint=ck, placement=pl, **sc,
                                          worst_error=pe, worst_leak=pl_, passed=bool(pe < .15 and pl_ < .08)))
                    print('D', draw, m, flush=True)
    res['fresh'] = D
    Path(HERE / 'tree_depth.json').write_text(json.dumps(res, indent=1))

if __name__ == '__main__':
    main()
