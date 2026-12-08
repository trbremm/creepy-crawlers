"""A touch skin for the tentacle, separate from the muscle segments (owner 2026-12-08: "What if we had separate tact organs from the
muscle segments on the tentacle? So that we could have more fine grained touch (more sensor cells than segments)").

Until now the touch part had one cell per muscle segment (tenttouch.py): the 8-segment arm had 8 touch cells, the 16-segment arm 16, and
each arm size needed its own touch school and port heads. Here the skin is its OWN ribbon:
  skin cells   placed every S metres along the arm (S = 2.5 cm in training: 64 cells, 4 per segment of a 16-segment arm), whatever the
               number of muscle segments. Each cell reads KT = 4 pressure points per side spread over its own patch of skin (the elastic
               skin of tenttouch.py, sampled at any place, since the object's shape is a distance function). One shared GRU cell, messages
               from its two neighbours each tick, and its own spacing S as an input (a body fact, like the bend cell's segment length).
  its port     each skin cell drives a ring of 16 points (as tentfield.RingHead: activities tanh, learned angles). Its field (the dipole,
               no trained read-out) is trained to say (side x spot, 0) at the cell's own place: the "dip" code of the field port, set in
               metres (spot width 0.1 m).
  to muscles   hand-written, geometric (like the port slice): muscle segment k reads the skin's field at its own centre z_k, linearly
               interpolated between the two nearest skin cells, and the port slice writes that as its clean ring. Nothing about the
               number of segments reaches the skin, and nothing about the number of skin cells reaches the muscles.
  receiver     the field-port bend cells fine-tuned by ES (tentfield_es.py, runs/tfield_bend_<s>_es_2_best.pt), unchanged.
One skin then serves 8, 12, 16 and 24 segments, and can be laid at other densities than it was trained at.

  SEED=1 python tentskin.py train      -> runs/tskin_<s>{TAG}.pt, results/feel/tskin_train_<s>{TAG}.json   (TRAIN_S=0.02,0.025,0.0333 cm)
  python tentskin.py quality           -> results/feel/tskin_quality{TAG}.json  (where the skin's arrow peaks, at many densities)
  python tentskin.py boards            -> results/feel/tskin_boards{TAG}.json   (3 skins x 3 receivers, 8/12/16/24 segments, densities)
"""
import os, sys, json, time, math
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('PRESS', '2')   # the double press of the touch school
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentfeel as _F   # first: it sets the muscle settings (MUSC, MUSCTH, MUSCG, ...) that tentacle.py reads on import
import tentacle as tt, tenttouch as tc
import torch, torch.nn as nn
E = os.environ.get
OUT = f'{HERE}/results/feel'
TAG = E('TAG', '')
KT = 4                                   # pressure points per side per skin cell
HID = int(E('SHID', '32'))
K = 16; TH = 2 * math.pi * np.arange(K) / K
W = 0.1                                  # spot width (m), as tentport.W
S0 = 0.025                               # spacing scale for the spacing input
TRAIN_S = tuple(float(x) for x in E('TRAIN_S', '0.02,0.025,0.0333').split(','))
NT = tc.NT                               # 90 ticks of 0.02 s (double press)


def radius(z): return tt.R0 + (tt.R1 - tt.R0) * np.clip(z / tt.LENGTH, 0, 1)


def cells(S):
    """skin-cell centres (m) for spacing S, and their pressure points (nc, 2, KT): X across (side 0 = +x), Z down"""
    nc = int(round(tt.LENGTH / S)); zc = (np.arange(nc) + 0.5) * tt.LENGTH / nc; s = tt.LENGTH / nc
    zp = zc[:, None] + ((np.arange(KT) + 0.5) / KT - 0.5)[None] * s; r = radius(zp) + tc.HS
    X = np.stack([r, -r], 1); Z = np.stack([zp, zp], 1); return zc, X, Z, s


def episode(S, shape, size, rot, zt, side, depth, rng):
    """the touch of tenttouch.episode (approach, light press, hold, firm press), read by the skin cells of spacing S. -> (NT, nc, 2 KT)"""
    zc, Xs, Zs, s = cells(S); sh = tc.SHAPES.index(shape) if isinstance(shape, str) else int(shape)
    zz = np.linspace(0, tt.LENGTH, 801); rr = radius(zz) + tc.HS
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if tc.sdf(sh, size, rot, side * mid, zt, side * rr, zz).min() > 0: hi = mid
        else: lo = mid
    x0 = side * hi; dts = tc.DT * tc.TICK; light = min(rng.uniform(0.002, 0.005), 0.8 * depth); skin = np.zeros((NT, len(zc), 2 * KT), np.float32)
    for i in range(NT):
        t = (i + 1) * dts
        if t < tc.T_APP: xx = x0 + side * 0.08 * (1 - t / tc.T_APP)
        elif t < tc.T_APP + tc.T_LIGHT: xx = x0 - side * light * (t - tc.T_APP) / tc.T_LIGHT
        elif t < tc.T_APP + tc.T_LIGHT + tc.T_LHOLD: xx = x0 - side * light
        else: u = t - tc.T_APP - tc.T_LIGHT - tc.T_LHOLD; xx = x0 - side * (light + (depth - light) * min(1.0, u / tc.T_PRESS))
        pen = np.maximum(0, -tc.sdf(sh, size, rot, xx, zt, Xs, Zs)); pen = np.maximum(0, pen + tc.NOISE * rng.standard_normal(pen.shape) * (pen > 0))
        skin[i] = np.log1p(1000 * pen).reshape(len(zc), 2 * KT)
    return skin


def target(S, zt, side):
    zc, *_ = cells(S); g = np.exp(-0.5 * ((zc - zt) / W) ** 2); return np.stack([side * g, 0 * g], 1).astype(np.float32)


def sample(rng):
    """a touch anywhere on the touched stretch (0.2-1.2 m), shapes and presses as tenttouch.sample"""
    shape = rng.integers(3); size = rng.uniform(0.03, 0.15); rot = rng.uniform(0, np.pi / 2 if shape == 1 else np.pi)
    return dict(shape=int(shape), size=size, rot=rot, zt=rng.uniform(0.215, 1.185), side=int(rng.choice([-1, 1])), depth=rng.uniform(0.004, 0.025))


class Skin(nn.Module):
    def __init__(self):
        super().__init__(); self.msg = nn.Sequential(nn.Linear(2 * HID, HID), nn.Tanh()); self.cell = nn.GRUCell(2 * KT + HID + 1, HID)
        self.ring = nn.Sequential(nn.Linear(HID, 16), nn.Tanh(), nn.Linear(16, K), nn.Tanh()); self.th = nn.Parameter(torch.tensor(TH, dtype=torch.float32))

    def forward(self, skin, S, turn=0.0):           # skin (B, T, nc, 2KT) -> field (B, nc, 2)
        B, T, n, _ = skin.shape; h = skin.new_zeros(B, n, HID); z = skin.new_zeros(B, 1, HID); sp = skin.new_full((B * n, 1), S / S0)
        for t in range(T):
            m = self.msg(torch.cat([torch.cat([z, h[:, :-1]], 1), torch.cat([h[:, 1:], z], 1)], 2))
            x = torch.cat([torch.cat([skin[:, t], m], 2).reshape(B * n, -1), sp], 1)
            h = self.cell(x, h.reshape(B * n, -1)).reshape(B, n, HID)
        a = self.ring(h); th = self.th + turn
        return (2.0 / K) * torch.stack([(a * torch.cos(th)).sum(-1), (a * torch.sin(th)).sum(-1)], -1)


def make_set(S, count, seed):
    rng = np.random.default_rng(seed); P = [sample(rng) for _ in range(count)]
    X = np.stack([episode(S, rng=rng, **p) for p in P]).astype(np.float16); Y = np.stack([target(S, p['zt'], p['side']) for p in P]); return X, Y, P


def train():
    seed = int(E('SEED', '1')); torch.manual_seed(seed); torch.set_num_threads(int(E('THREADS', '1'))); t0 = time.time()
    data = {S: make_set(S, int(E('NDATA', '1500')), 5000 * seed + int(S * 1e4)) for S in TRAIN_S}; print('data', f'{time.time() - t0:.0f}s', flush=True)
    net = Skin(); opt = torch.optim.Adam(net.parameters(), lr=3e-3); steps = int(E('STEPS', '2500')); hist = []
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    for it in range(steps):
        S = TRAIN_S[it % len(TRAIN_S)]; X, Y, _ = data[S]; idx = np.random.default_rng(seed * 10**6 + it).choice(len(X), 32, replace=False)
        loss = ((net(torch.from_numpy(X[idx].astype(np.float32)), S) - torch.from_numpy(Y[idx])) ** 2).mean()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sch.step()
        if it % 100 == 0 or it == steps - 1:
            hist.append(dict(it=it, S=S, loss=float(loss))); print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
            torch.save(net.state_dict(), f'{HERE}/runs/tskin_{seed}{TAG}.pt')
    json.dump(dict(seed=seed, train_s=TRAIN_S, hist=hist, seconds=round(time.time() - t0)), open(f'{OUT}/tskin_train_{seed}{TAG}.json', 'w'), indent=1)


def load(seed):
    net = Skin(); net.load_state_dict(torch.load(f'{HERE}/runs/tskin_{seed}{TAG}.pt', weights_only=True)); net.eval(); return net


@torch.no_grad()
def fields(net, S, skins, turn=0.0):
    return np.concatenate([net(torch.from_numpy(np.stack(skins[i:i + 50]).astype(np.float32)), S, turn).numpy() for i in range(0, len(skins), 50)])


QS = (0.0125, 0.0167, 0.02, 0.025, 0.0333, 0.05, 0.08)


def _quality(args):
    g, S = args; torch.set_num_threads(1); net = load(g); X, Y, P = make_set(S, 300, 99_000 + int(S * 1e4)); Q = fields(net, S, list(X.astype(np.float32)))
    zc, *_ = cells(S); pk = np.abs(Q[..., 0]).argmax(1); side = np.sign(Q[np.arange(len(P)), pk, 0])
    return f's{g}_S{S}', dict(cells=len(zc), mse=float(((Q - Y) ** 2).mean()), within_5cm=float(np.mean([abs(zc[k] - p['zt']) <= 0.05 for k, p in zip(pk, P)])),
                              within_10cm=float(np.mean([abs(zc[k] - p['zt']) <= 0.1 for k, p in zip(pk, P)])), side_right=float(np.mean([s == p['side'] for s, p in zip(side, P)])),
                              peak=float(np.abs(Q[np.arange(len(P)), pk, 0]).mean()))


def quality():
    from multiprocessing import Pool
    with Pool(int(E('PROCS', '4'))) as pool: res = dict(pool.map(_quality, [(g, S) for g in (1, 2, 3) for S in QS]))
    for k, v in res.items(): print(k, json.dumps({a: round(x, 3) for a, x in v.items()}), flush=True)
    json.dump(res, open(f'{OUT}/tskin_quality{TAG}.json', 'w'), indent=1)


# ---------------------------------------------------------------- joined to the arm
def to_segments(Q, S, n):
    """the hand-written resample: each muscle segment's field = the skin's field at the segment's centre (linear interpolation)"""
    zc, *_ = cells(S); zk = (np.arange(n) + 0.5) * tt.LENGTH / n
    return np.stack([np.stack([np.interp(zk, zc, q[:, 0]), np.interp(zk, zc, q[:, 1])], 1) for q in Q]).astype(np.float32)


def skin_fields(n, g, ps, S, turn=0.0):
    """skin g's field resampled onto n segments, for the board touches ps (skins made with the sender's rng, as tentfield.sender_field)"""
    rng = np.random.default_rng(g + 900); sl = tt.LENGTH / n; X = []
    for p in ps: X.append(episode(S, p['shape'], p['size'], p['rot'], (p['seg'] + p['along']) * sl, p['side'], rng.uniform(0.004, 0.025), rng))
    return to_segments(fields(load(g), S, X, turn), S, n)


def _board(args):
    n, b, conds = args
    import tentcomb as C, tentfeel as F, tentport as T, tentfield as TF
    C.set_n(n); torch.set_num_threads(1); net = TF.Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tfield_bend_{b}_es_2_best.pt', weights_only=True))
    ps = C.touches(n, int(E('NTEST', '300')), 77_700 + n); late = int(0.4 / F.DTT); out = {}
    for c in conds:
        if c == 'designed': out[c] = T._held(ps, lambda i: TF.RingCell(net, T.Schedule(n, TF.field_spot(n, ps[i])))); continue
        if c == 'zero': out[c] = T._held(ps, lambda i: TF.RingCell(net, T.Schedule(n, np.zeros((n, 2), np.float32)))); continue
        if c.startswith('ring'):     # the old per-segment senders (touch school + ring head), for n not in their files skip
            g = int(c[4]); Q = TF.sender_field(n, g, ps); on = late if c.endswith('late') else 0
            out[c] = T._held(ps, lambda i: TF.RingCell(net, T.Schedule(n, Q[i], on=on))); continue
        # skin<g>_S<spacing>[_late|_shuf]
        parts = c.split('_'); g = int(parts[0][4:]); S = float(parts[1][1:]); Q = skin_fields(n, g, ps, S)
        if 'shuf' in parts: Q = Q[np.roll(np.arange(len(Q)), 1)]
        on = late if 'late' in parts else 0
        out[c] = T._held(ps, lambda i: TF.RingCell(net, T.Schedule(n, Q[i], on=on)))
    return f'n{n}_b{b}', out


def boards():
    from multiprocessing import Pool
    jobs = []
    for n in (8, 12, 16, 24):
        for b in (1, 2, 3):
            base = ['designed'] + [f'skin{g}_S0.025' for g in (1, 2, 3)]
            if n in (16, 24): base += [f'skin{g}_S0.025_late' for g in (1, 2, 3)] + [f'skin{g}_S{S}' for g in (1, 2, 3) for S in (0.0125, 0.05)]
            if n == 16: base += ['zero', 'skin1_S0.025_shuf']
            for i in range(0, len(base), 3): jobs.append((n, b, base[i:i + 3]))
    res = {}
    with Pool(int(E('PROCS', '4'))) as pool:
        for k, v in pool.imap_unordered(_board, jobs):
            res.setdefault(k, {}).update(v); print(k, json.dumps({a: round(x['held'], 3) for a, x in v.items()}), flush=True)
            json.dump(res, open(f'{OUT}/tskin_boards{TAG}.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'train': train, 'quality': quality, 'boards': boards}[sys.argv[1]]()
