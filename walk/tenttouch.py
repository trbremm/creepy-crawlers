"""Touch-only school (owner, 2026-12-05: "a touch only school. The tentacle doesn't move, only feels and tries to imagine what it is
touching. The training moves different object shapes and sizes at different touch points with different pressure").

World (MuJoCo): the tentacle hangs still (no joints: n capsules welded in a straight line under the ceiling). An object is pressed into
it from the side: it approaches along the surface normal at a chosen touch point (segment, place along it, side), presses to a chosen
depth (the pressure) and holds. Shapes (all lying across the view, so the problem is planar): round (cylinder), square (box, any
rotation), long (capsule lying in the plane, any rotation). Size = the shape's half-width, 3-15 cm.
Skin: each segment has K=8 places along it x 2 sides = 16 pressure points; each reads how far the object squeezes the 1 cm skin there
(an elastic-skin model: MuJoCo's point contacts give one point per touch and would hide the shape).

Brain (PyTorch, trained by gradient; cognition lesson: one shared local rule, relative terms):
  every segment runs the SAME cell: a GRU over time on its own 16 pressure points plus messages from its two neighbours (R rounds of
  message passing per tick); no cell knows its index. Readouts:
  - where: each cell says "the touch is centred on me" (softmax over cells) + its own offset along itself + side
  - what: attention-pooled cell states -> shape (3 classes), size (log), pressure (log force)
  - imagine: the pooled state draws the object's outline on a 24 x 24 grid (36 cm square) centred on the predicted touch point,
    in the segment's frame (x across the arm, towards the object = +), so the drawing is in relative terms too.
Easy-first curriculum (cognition lesson): the first epochs use only big, firm touches.
Generalisation tests: touches on segments never touched in training (train segments 1-5 of 8; test 0, 6, 7), sizes never seen
(16-20 cm), lighter / firmer presses than trained, and the same brain on a 12-segment tentacle.
Controls: shuffled touch (each episode's skin paired with another episode's labels) and an untied brain (each segment its own cell).

  python tenttouch.py data        -> runs/touch_data*.npz
  SEED=1 VAR=shared|untied|shuffled python tenttouch.py train   -> runs/ttouch_<var>_<seed>.pt, results/ttouch_<var>_<seed>.json
"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentacle as tt
E = os.environ.get
K, DT, TICK = 8, 0.002, 10            # pressure points per side per segment (2.5 cm apart on 8 segments); physics step; a sense reading every 0.02 s
T_APP, T_PRESS, T_HOLD = 0.4, 0.4, 0.4  # approach (from 8 cm away), press to depth, hold
PRESS = int(E('PRESS', '1'))            # 2 (owner 2026-12-05 "Do it"): light-then-firm double press: approach, squeeze 2-5 mm, hold, then firm
T_LIGHT, T_LHOLD = 0.3, 0.3
NT = int((T_APP + T_PRESS + T_HOLD + (T_LIGHT + T_LHOLD if PRESS == 2 else 0)) / (DT * TICK))
DPRE = ('' if PRESS == 1 else '2') + E('DSET', '')   # data files runs/touch{DPRE}_*.npz; DSET=_n16 (2026-12-06): the 16-segment arm
SHAPES = ('round', 'square', 'long')
G, GW = 24, 0.36                        # imagination grid: G x G cells over GW metres


HS = 0.01                               # skin thickness (m) over the capsule surface
KSKIN = 300.0                           # N per m of skin squeezed, per pressure point
NOISE = float(E('NOISE', '0.0002'))     # sensor noise, m of squeeze


def sdf(shape, size, rot, cx, cz, X, Z):
    """signed distance (m) from points (X across, Z down) to the object centred at (cx, cz); negative inside"""
    X = X - cx; Z = Z - cz
    if shape == 0: return np.hypot(X, Z) - size
    ca, sa = np.cos(rot), np.sin(rot); u = ca * X + sa * Z; v = -sa * X + ca * Z
    if shape == 1:
        qu, qv = np.abs(u) - size, np.abs(v) - size
        return np.hypot(np.maximum(qu, 0), np.maximum(qv, 0)) + np.minimum(np.maximum(qu, qv), 0)
    uu = np.clip(u, -size, size); return np.hypot(u - uu, v) - 0.5 * size


def skin_points(n, kk=K):
    """pressure points: (n, 2, kk) positions; side 0 = +x, side 1 = -x; Z measured down from the ceiling"""
    sl = tt.LENGTH / n; r0 = tt.radii(n); Xs = np.zeros((n, 2, kk)); Zs = np.zeros((n, 2, kk))
    for k in range(n):
        a = (np.arange(kk) + 0.5) / kk; rr = r0[k] + (r0[min(k + 1, n - 1)] - r0[k]) * a if n > 1 else r0[k] + 0 * a
        Zs[k, :, :] = (k + a) * sl; Xs[k, 0] = rr + HS; Xs[k, 1] = -(rr + HS)
    return Xs, Zs


def episode(n, shape, size, rot, seg, along, side, depth, rng=None):
    """Elastic skin (each pressure point reads how far the object squeezes the skin there; MuJoCo point contacts would give one point
    per touch and hide the shape). The object approaches along x from side +-1 at the height of `along` on segment `seg`, reaches the
    skin, presses `depth` further and holds. Returns skin (NT, n, 2K) in mm of squeeze (log1p) and labels."""
    rng = rng or np.random.default_rng(); sh = SHAPES.index(shape); sl = tt.LENGTH / n; zc = (seg + along) * sl
    Xs, Zs = skin_points(n); zz = np.linspace(0, tt.LENGTH, 801); rr = np.interp(zz, np.linspace(0, tt.LENGTH, n), tt.radii(n)) + HS
    def touch_x():   # object centre x at first contact with the skin surface on its side
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if sdf(sh, size, rot, side * mid, zc, side * rr, zz).min() > 0: hi = mid
            else: lo = mid
        return side * hi
    x0 = touch_x(); skin = np.zeros((NT, n, 2 * K)); dts = DT * TICK; light = min(rng.uniform(0.002, 0.005), 0.8 * depth); xs = []
    for i in range(NT):
        t = (i + 1) * dts
        if t < T_APP: xx = x0 + side * 0.08 * (1 - t / T_APP)
        elif PRESS == 2 and t < T_APP + T_LIGHT: xx = x0 - side * light * (t - T_APP) / T_LIGHT
        elif PRESS == 2 and t < T_APP + T_LIGHT + T_LHOLD: xx = x0 - side * light
        elif PRESS == 2:
            u = t - T_APP - T_LIGHT - T_LHOLD; xx = x0 - side * (light + (depth - light) * min(1.0, u / T_PRESS))
        elif t < T_APP + T_PRESS: xx = x0 - side * depth * (t - T_APP) / T_PRESS
        else: xx = x0 - side * depth
        xs.append(xx); pen = np.maximum(0, -sdf(sh, size, rot, xx, zc, Xs, Zs))
        pen = np.maximum(0, pen + NOISE * rng.standard_normal(pen.shape) * (pen > 0))
        skin[i] = np.log1p(1000 * pen).reshape(n, 2 * K)
    force = float(KSKIN * np.maximum(0, -sdf(sh, size, rot, x0 - side * depth, zc, Xs, Zs)).sum())
    return skin, dict(shape=sh, size=size, rot=rot, seg=seg, along=along, side=side, depth=depth, force=force, cx=float(abs(x0 - side * depth)), **({'xs': xs} if E('REC') else {}))


def outline(shape, size, rot, side, depth_x):
    if side < 0: rot = np.pi - rot   # mirror, so that the object is always on the + side
    """the object's cross-section on the G x G grid centred on the touch point; axis 0 = across the arm (towards the object = +),
    axis 1 = along the arm (down = +). depth_x = distance from the touch point to the object's centre along the normal."""
    c = (np.arange(G) + 0.5) / G * GW - GW / 2; X, Z = np.meshgrid(c, c, indexing='ij'); X = X - depth_x
    if shape == 0: return (X ** 2 + Z ** 2 <= size ** 2).astype(np.float32)
    ca, sa = np.cos(rot), np.sin(rot); u = ca * X + sa * Z; v = -sa * X + ca * Z
    if shape == 1: return ((np.abs(u) <= size) & (np.abs(v) <= size)).astype(np.float32)
    # capsule: half-length size along its axis (u after the 90 deg turn), radius size/2
    uu = np.clip(u, -size, size); return (((u - uu) ** 2 + v ** 2) <= (0.5 * size) ** 2).astype(np.float32)


def sample(rng, n, segs, sizes=(0.03, 0.15), depths=(0.004, 0.025)):
    shape = SHAPES[rng.integers(3)]; size = rng.uniform(*sizes); rot = rng.uniform(0, np.pi / 2 if shape == 'square' else np.pi)
    return dict(n=n, shape=shape, size=size, rot=rot, seg=int(rng.choice(segs)), along=rng.uniform(0.15, 0.85), side=int(rng.choice([-1, 1])), depth=rng.uniform(*depths))


def make(args):
    name, n, segs, sizes, depths, count, seed = args; rng = np.random.default_rng(seed); S, L = [], []
    for _ in range(count):
        p = sample(rng, n, segs, sizes, depths); sk, lab = episode(**p, rng=rng)
        # where the object's centre sits relative to the touch point, along the normal, at the end (for the outline)
        lab['n'] = n; S.append(sk.astype(np.float32)); L.append(lab)
    return name, np.array(S), L


def data():
    from multiprocessing import Pool
    sets = [('train', 8, (1, 2, 3, 4, 5), (0.03, 0.15), (0.004, 0.025), 12000, 1),
            ('test_in', 8, (1, 2, 3, 4, 5), (0.03, 0.15), (0.004, 0.025), 1500, 2),
            ('test_newseg', 8, (0, 6, 7), (0.03, 0.15), (0.004, 0.025), 1500, 3),
            ('test_bigger', 8, (1, 2, 3, 4, 5), (0.16, 0.20), (0.004, 0.025), 1000, 4),
            ('test_press', 8, (1, 2, 3, 4, 5), (0.03, 0.15), (0.03, 0.04), 1000, 5),
            ('test_n12', 12, tuple(range(12)), (0.03, 0.15), (0.004, 0.025), 1000, 6)]
    jobs = []
    for nm, n, segs, sz, dp, cnt, sd in sets:
        per = 250
        for j in range(0, cnt, per): jobs.append((nm, n, segs, sz, dp, min(per, cnt - j), sd * 1000 + j))
    t0 = time.time()
    with Pool(int(E('PROCS', '4'))) as pool: out = pool.map(make, jobs)
    for nm, *_ in sets:
        S = np.concatenate([s for k, s, _ in out if k == nm]); L = sum([l for k, _, l in out if k == nm], [])
        keys = L[0].keys(); np.savez_compressed(f'{HERE}/runs/touch{DPRE}_{nm}.npz', skin=S, **{k: np.array([l[k] for l in L]) for k in keys})
        print(nm, S.shape, f'{time.time() - t0:.0f}s', flush=True)



# ---------------------------------------------------------------- the brain
import torch, torch.nn as nn, torch.nn.functional as F
HID = int(E('HID', '48'))


def load(name):
    z = np.load(f'{HERE}/runs/touch{DPRE}_{name}.npz'); d = {k: z[k] for k in z.files}
    d['grid'] = np.stack([outline(int(s), sz, r, sd, cx) for s, sz, r, sd, cx in zip(d['shape'], d['size'], d['rot'], d['side'], d['cx'])]).astype(np.float32)
    return d


class Brain(nn.Module):
    """VAR=shared: one cell for every segment; untied: each segment its own cell (n fixed at 8)"""
    def __init__(self, untied=False, n=8):
        super().__init__(); self.untied = untied; ni = 2 * K + HID
        self.msg = nn.Sequential(nn.Linear(2 * HID, HID), nn.Tanh())
        self.cells = nn.ModuleList([nn.GRUCell(ni, HID) for _ in range(n if untied else 1)])
        self.where = nn.Linear(HID, 3)             # centred-on-me logit, along (0-1), side logit
        self.what = nn.Sequential(nn.Linear(HID, 64), nn.Tanh(), nn.Linear(64, 3 + 2))   # shape logits, log size, log force
        self.imag = nn.Sequential(nn.Linear(HID, 128), nn.Tanh(), nn.Linear(128, G * G))

    def forward(self, skin):                      # skin (B, T, n, 2K)
        B, T, n, _ = skin.shape; h = skin.new_zeros(B, n, HID); z = skin.new_zeros(B, 1, HID)
        for t in range(T):
            nb = torch.cat([torch.cat([z, h[:, :-1]], 1), torch.cat([h[:, 1:], z], 1)], 2); m = self.msg(nb)
            x = torch.cat([skin[:, t], m], 2)
            if self.untied: h = torch.stack([c(x[:, k], h[:, k]) for k, c in enumerate(self.cells)], 1)
            else: h = self.cells[0](x.reshape(B * n, -1), h.reshape(B * n, -1)).reshape(B, n, HID)
        w = self.where(h); att = F.softmax(w[..., 0], 1); pooled = (att[..., None] * h).sum(1)
        return w, att, self.what(pooled), self.imag(pooled).reshape(B, G, G)


def losses(out, b):
    w, att, what, img = out; seg = b['seg']; ar = torch.arange(len(seg))
    L = dict(seg=F.cross_entropy(w[..., 0], seg), along=F.mse_loss(torch.sigmoid(w[ar, seg, 1]), b['along']) * 10,
             side=F.binary_cross_entropy_with_logits(w[ar, seg, 2], (b['side'] > 0).float()),
             shape=F.cross_entropy(what[:, :3], b['shape']), size=F.mse_loss(what[:, 3], torch.log(b['size'])),
             force=F.mse_loss(what[:, 4], torch.log1p(b['force'])), imag=F.binary_cross_entropy_with_logits(img, b['grid']))
    return L


def batchify(d, idx, shuffle_labels=None):
    lab = idx if shuffle_labels is None else shuffle_labels[idx]
    b = dict(skin=torch.from_numpy(d['skin'][idx]))
    for k, tp in (('seg', torch.long), ('shape', torch.long), ('along', torch.float32), ('side', torch.float32), ('size', torch.float32), ('force', torch.float32)):
        b[k] = torch.as_tensor(d[k][lab], dtype=tp)
    b['grid'] = torch.from_numpy(d['grid'][lab]); return b


@torch.no_grad()
def evaluate(net, d, bs=500):
    R = {k: [] for k in ('seg', 'seg1', 'along_cm', 'side', 'shape', 'size_cm', 'force_rel', 'iou')}; sl = tt.LENGTH / d['skin'].shape[2]
    for i in range(0, len(d['seg']), bs):
        idx = np.arange(i, min(i + bs, len(d['seg']))); b = batchify(d, idx); w, att, what, img = net(b['skin']); ps = w[..., 0].argmax(1); ar = torch.arange(len(idx))
        R['seg'] += (ps == b['seg']).tolist(); R['seg1'] += ((ps - b['seg']).abs() <= 1).tolist()
        R['along_cm'] += (100 * sl * ((ps + torch.sigmoid(w[ar, ps, 1])) - (b['seg'] + b['along'])).abs()).tolist()
        R['side'] += ((w[ar, ps, 2] > 0) == (b['side'] > 0)).tolist(); R['shape'] += (what[:, :3].argmax(1) == b['shape']).tolist()
        R['size_cm'] += (100 * (torch.exp(what[:, 3]) - b['size']).abs()).tolist(); R['force_rel'] += ((torch.expm1(what[:, 4]) - b['force']).abs() / b['force'].clamp(min=0.5)).tolist()   # relative error, floor 0.5 N
        p = torch.sigmoid(img) > 0.5; g = b['grid'] > 0.5; R['iou'] += ((p & g).sum((1, 2)) / (p | g).sum((1, 2)).clamp(min=1)).tolist()
    out = {k: float(np.median(v) if k == 'force_rel' else np.mean(v)) for k, v in R.items()}
    out['shape_by_class'] = [float(np.mean(np.array(R['shape'])[d['shape'] == c])) for c in range(3)]
    return out


def train():
    seed, var = int(E('SEED', '1')), E('VAR', 'shared'); epochs = int(E('EPOCHS', '30')); torch.manual_seed(seed); rng = np.random.default_rng(seed)
    torch.set_num_threads(int(E('THREADS', '1'))); name = f'ttouch{DPRE}_{var}_{seed}{E("TAG", "")}'
    tr = load('train'); net = Brain(untied=var == 'untied'); opt = torch.optim.Adam(net.parameters(), lr=2e-3)
    shuf = rng.permutation(len(tr['seg'])) if var == 'shuffled' else None
    easy = np.nonzero((tr['size'] > 0.08) & (tr['depth'] > 0.012))[0]; ck = f'{HERE}/runs/{name}_last.pt'; ep0 = 0; hist = []
    if os.path.exists(ck):
        z = torch.load(ck, weights_only=False); net.load_state_dict(z['net']); opt.load_state_dict(z['opt']); ep0, hist = z['ep'], z['hist']; rng.bit_generator.state = z['rng']; print('resumed at', ep0, flush=True)
    t0 = time.time()
    for ep in range(ep0, epochs):
        pool = easy if ep < 3 else np.arange(len(tr['seg']))   # easy first: big, firm touches (cognition lesson)
        perm = rng.permutation(pool); tot = {}
        for i in range(0, len(perm) - 63, 128):
            b = batchify(tr, perm[i:i + 128], shuf); L = losses(net(b['skin']), b); loss = sum(L.values())
            opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
            for k, v in L.items(): tot[k] = tot.get(k, 0) + float(v.detach())
        hist.append({k: v / max(1, len(perm) // 128) for k, v in tot.items()}); print(f'ep {ep} ' + ' '.join(f'{k} {v:.3f}' for k, v in hist[-1].items()) + f'  {time.time() - t0:.0f}s', flush=True)
        torch.save(dict(net=net.state_dict(), opt=opt.state_dict(), ep=ep + 1, hist=hist, rng=rng.bit_generator.state), ck[:-3] + '_tmp.pt'); os.replace(ck[:-3] + '_tmp.pt', ck)
    torch.save(net.state_dict(), f'{HERE}/runs/{name}.pt'); res = {}; mg = tr['grid'].mean(0)
    for ts_ in ('test_in', 'test_newseg', 'test_bigger', 'test_press', 'test_n12'):
        if var == 'untied' and ts_ == 'test_n12': continue
        d = load(ts_); res[ts_] = evaluate(net, d)
        g = mg > 0.5; gt = d['grid'] > 0.5; res[ts_]['iou_mean_guess'] = float(np.mean((g & gt).sum((1, 2)) / np.maximum(1, (g | gt).sum((1, 2)))))
        res[ts_]['size_cm_median_guess'] = float(100 * np.mean(np.abs(np.median(tr['size']) - d['size']))); print(ts_, json.dumps(res[ts_]), flush=True)
    json.dump(dict(var=var, seed=seed, epochs=epochs, hist=hist, test=res), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    if sys.argv[1] == 'data': data()
    elif sys.argv[1] == 'train': train()
