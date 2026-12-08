"""Leg part (bug/, LOG 2026-12-08 06:05): one leg's controller as a small ribbon volume (2 slices x 16 points, the board.py volume with
4 input channels and 2 read-outs). In: the wave at its segment (y), the steer line at its segment (s), its own swing angle (a / AMAX) and
lift (2h - 1). Out: swing speed and lift speed in [-1, 1] (milli.py muscles). The right leg runs the REFLECTED part (input gains on y and s
negated; PARTS.md, operations), so one part serves both sides.
Taught by imitation of the reflex teacher of handcheck.py (foot down while y > 0; swing back while down, forward while up, pulled to the
centre; stroke x (1 - 1.5 max(0, s))), first on walks driven by the teacher, then on walks driven by the part itself, labelled by the
teacher (DAgger). Waves are the ideal invert wave here (period 16-28 ticks); the bug feeds the trained wave part instead.
  SEED=1 python leg.py          -> runs/leg_s<seed>.pt, results/leg_s<seed>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'walk'))
import vol as V
import milli as M, crawl as C
from handcheck import teacher
import cord
W2, K = V.W2, V.K
SEED, NS, ROUNDS, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('NS', '4')), int(os.environ.get('ROUNDS', '3')), int(os.environ.get('STEPS', '1500'))
NSLICE, CIN, COUT, CROP = 2, 4, 2, 120
os.makedirs(f'{HERE}/runs', exist_ok=True); os.makedirs(f'{HERE}/results', exist_ok=True)


class Part(torch.nn.Module):
    """the board.py / wave2.Vol volume (D = 1) with CIN input channels and COUT read-outs"""
    def __init__(self, seed, cin=CIN, cout=COUT):
        super().__init__(); g = torch.Generator().manual_seed(seed); u = torch.rand(K, 3, generator=g); s = 0.5
        r = torch.sqrt(u[:, 0]).clamp(0.05, 0.95); self.r_raw = torch.nn.Parameter(torch.log(r / (1 - r)))
        self.th = torch.nn.Parameter(2 * math.pi * u[:, 1]); z = u[:, 2].clamp(0.02, 0.98); self.z_raw = torch.nn.Parameter(torch.log(z / (1 - z)))
        self.B = torch.nn.Parameter(s * torch.randn(4, generator=g)); self.G = torch.nn.Parameter(s * torch.randn(4, generator=g)); self.A = torch.nn.Parameter(s * torch.randn((), generator=g))
        self.bias = torch.nn.Parameter(0.1 * torch.randn(K, generator=g)); self.gin = torch.nn.Parameter(0.5 * torch.randn(K, cin, generator=g))
        self.ro = torch.nn.Parameter(0.5 * torch.randn(K, cout, generator=g)); self.c = torch.nn.Parameter(torch.zeros(cout))

    def params(self, detach=False):
        f = (lambda t: t.detach()) if detach else (lambda t: t)
        return dict(r=f(torch.sigmoid(self.r_raw)), th=f(self.th), z=f(torch.sigmoid(self.z_raw)), B=f(self.B), G=f(self.G), A=f(self.A),
                    bias=f(self.bias), gin=f(self.gin), ro=f(self.ro), c=f(self.c))


def reflect(p, chans=(0, 1)):
    """the same part for the other side: input gains on the given channels negated"""
    q = dict(p); g = p['gin'].clone(); g[:, list(chans)] = -g[:, list(chans)]; q['gin'] = g; return q


def wave(t, ns, P, ph):
    return np.array([(-1) ** i * np.sin(2 * np.pi * (t - (i + 1)) / P + ph) for i in range(ns)])


def legs_ribbon(p, ns, B=1):
    """one Ribbon holding every leg of B bodies: 2 * ns legs, each its own 2-slice part, left = p, right = reflect(p); kept apart by
    building them as separate ribbons stacked in the batch (no links between legs)."""
    return V.Ribbon([p], [0] * NSLICE, B=B * ns), V.Ribbon([reflect(p)], [0] * NSLICE, B=B * ns)


def leg_inputs(y, s, a, h):
    """per leg [n, 4]: y, s at the leg's segment in the leg's own frame NOT applied (the reflected part does the sign), angle, lift"""
    return np.stack([y, s, a / C.AMAX, 2 * h - 1], 1)


def rollout(p, ns, P, ph, sline, steps, rng, beta=0.0, record=True, noise=0.05):
    """one body; the part drives (beta = 0) or the teacher (beta = 1) or a mix per tick. Returns recorded (inputs, teacher actions) per leg
    in the leg's own frame and the body's info."""
    e = M.Millipede(ns); e.reset(int(rng.integers(1 << 30))); L, R = legs_ribbon(p, ns) if p is not None else (None, None)
    X, Y = [], []; side = e.side; sg = e.sg
    for t in range(steps):
        y = wave(t, ns, P, ph) + noise * rng.standard_normal(ns); s = np.full(ns, sline[t])
        x = leg_inputs(y[sg], s[sg], e.a, e.h)
        sw, lf = teacher(y[sg], e.a, e.h, s[sg], side)                    # teacher in body terms: it applies the side itself
        tgt = np.stack([sw, lf], 1)
        if p is not None and rng.random() >= beta:
            with torch.no_grad():
                xl = torch.tensor(x[0::2], dtype=torch.float32)[:, None, :].expand(-1, NSLICE, -1); xr = torch.tensor(x[1::2], dtype=torch.float32)[:, None, :].expand(-1, NSLICE, -1)
                ol, orr = L.step(xl)[:, -1], R.step(xr)[:, -1]
            act = np.zeros((e.n, 2)); act[0::2] = ol.numpy(); act[1::2] = orr.numpy()
        else:
            act = tgt
            if p is not None:
                with torch.no_grad():
                    L.step(torch.tensor(x[0::2], dtype=torch.float32)[:, None, :].expand(-1, NSLICE, -1)); R.step(torch.tensor(x[1::2], dtype=torch.float32)[:, None, :].expand(-1, NSLICE, -1))
        if record: X.append(x); Y.append(tgt)
        *_, info = e.step(act)
    return (np.array(X), np.array(Y)) if record else None, info


def dataset(p, n, rng, beta, steps=240):
    Xs, Ys = [], []
    for _ in range(n):
        P = rng.uniform(16, 28); ph = rng.uniform(0, 2 * np.pi); sl = cord.line(1, steps, rng)[0].numpy() * (rng.random() < 0.7)
        (X, Y), _ = rollout(p, NS, P, ph, sl, steps, rng, beta)
        # raw body-frame inputs for every leg; right legs are run by the reflected part, which flips y and s itself
        Xs.append(X.transpose(1, 0, 2)); Ys.append(Y.transpose(1, 0, 2))
    X = np.concatenate(Xs); Y = np.concatenate(Ys); right = np.tile(np.arange(2 * NS) % 2 == 1, n)
    return torch.tensor(X, dtype=torch.float32), torch.tensor(Y, dtype=torch.float32), torch.tensor(right)


def fit(net, data, steps, rng, opt):
    X, Y, right = data; t0 = time.time(); Tn = X.shape[1]
    for step in range(1, steps + 1):
        idx = torch.tensor(rng.integers(0, len(X), 64)); t0w = int(rng.integers(0, Tn - CROP + 1)); x, y, rt = X[idx, t0w:t0w + CROP], Y[idx, t0w:t0w + CROP], right[idx]
        p = net.params(); pl, pr = p, reflect(p)
        Ll, Lr = V.Ribbon([pl], [0] * NSLICE, B=64), V.Ribbon([pr], [0] * NSLICE, B=64)
        # run both and pick per row (cheap: 2 slices)
        outs = []
        for t in range(CROP):
            xt = x[:, t][:, None, :].expand(-1, NSLICE, -1); ol = Ll.step(xt, W2.NOISE)[:, -1]; orr = Lr.step(xt, W2.NOISE)[:, -1]
            outs.append(torch.where(rt[:, None], orr, ol))
        out = torch.stack(outs, 1); loss = ((out[:, 10:] - y[:, 10:]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: print(f'leg s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    return loss.item()


def walk_test(p, ns, P=22.0, s=0.0, steps=500, seed=0, teach=False):
    rng = np.random.default_rng(seed); _, info = rollout(None if teach else p, ns, P, 0.0, np.full(steps, s), steps, rng, beta=1.0 if teach else 0.0, record=False)
    return dict(dist=float(np.hypot(info['x'], info['y'])), heading=float(info['heading']), belly=float(info['belly']))


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 7); net = Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []
    data = dataset(None, 24, rng, 1.0)
    for r in range(ROUNDS):
        loss = fit(net, data, STEPS, rng, opt); p = net.params(True)
        w = walk_test(p, NS); hist.append(dict(round=r, loss=loss, walk=w)); print(f'leg s{SEED} round {r} loss {loss:.4f} walk {w}', flush=True)
        if r < ROUNDS - 1:
            new = dataset(p, 24, rng, 0.0); data = tuple(torch.cat([a, b]) for a, b in zip(data, new))
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/leg_s{SEED}.pt'); p = net.params(True); ev = {}
    for ns in (3, 4, 5, 6, 8):
        for s in (-1.0, -0.5, 0.0, 0.5, 1.0):
            ev[f'ns{ns}_s{s:+.1f}'] = dict(part=walk_test(p, ns, s=s), teacher=walk_test(p, ns, s=s, teach=True))
        print(f"leg s{SEED} ns {ns}: straight part {ev[f'ns{ns}_s+0.0']['part']['dist']:.1f} m teacher {ev[f'ns{ns}_s+0.0']['teacher']['dist']:.1f} m; "
              f"s=+0.5 heading part {ev[f'ns{ns}_s+0.5']['part']['heading']:.2f} teacher {ev[f'ns{ns}_s+0.5']['teacher']['heading']:.2f}", flush=True)
    json.dump(dict(seed=SEED, ns_train=NS, rounds=ROUNDS, steps=STEPS, hist=hist, test=ev), open(f'{HERE}/results/leg_s{SEED}.json', 'w'), indent=1)


def load(seed):
    net = Part(seed); net.load_state_dict(torch.load(f'{HERE}/runs/leg_s{seed}.pt', map_location='cpu')['state']); return net.params(True)


if __name__ == '__main__':
    main()
