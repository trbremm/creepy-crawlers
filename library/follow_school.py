"""FOLLOW school (thread "Replace hand-written rules with trained skills", 2026-12-09): a leaky follower cell for turning by bending.
The bend board (library/bendsteer.py ARM=joint, PR 62) passes each joint's bend to the next through a relay piece (a pure delay of one segment
of travel) and eats 14.0 food at 12 segments against the hand follow-the-leader rule's 17.2. Exact controls on the same odometer (LOG 2026-12-09
08:58): an exact delay eats as the relay board (13.7), an exact LEAKY follower (out += (in - out) / 5 per odometer tick, the hand rule on the
odometer clock) as the hand rule (17.8). So the missing skill is the leak, not precision. This school teaches it as one cell.

Cell on the standard port: [F(lead bend, 0), P, P], output = arrow x of slice OUT (2 by default). Teacher: y_t = y_{t-1} + (x_t - y_{t-1}) / RATE,
one tick late (the port lag). Input: bug/cord.line (steps and ramps in [-1, 1], holds 8-60 ticks). Averaged links at mixed density per batch
(0.5-3x, jitter 0.05; density.DenseStrip(norm=True)). 3,000 steps, batch 32, 120 ticks.
  SEED=1 python library/follow_school.py -> library/parts/follow_avg_s<seed>.{pt,json}, library/results/follow_school_s<seed>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
BUG = os.path.join(HERE, '..', 'bug')
if BUG not in sys.path: sys.path.insert(0, BUG)
import port as PT, lib, density as DN, school as SC
from cord import line
torch.set_num_threads(int(os.environ.get('THREADS', '1'))); DN.KEEP_HEAR = False
SEED, STEPS, RATE = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), float(os.environ.get('RATE', '5'))
LAY, OUT = ['F', 'P', 'P'], int(os.environ.get('OUT', '2'))
MS = [0.5, 0.75, 1.0, 2.0, 3.0]; WARM = 5; TOL = 0.10
CHAIN = int(os.environ.get('CHAIN', '0'))   # v2 (CHAIN = max cells): fine-tune follow_avg_s<seed> as a chain of 2..CHAIN cells, each hearing the one before
                                            # one tick late (as the bend board's joints hear each other's bends); every cell scored against the
                                            # teacher applied k times. v1 cells passed alone but their gain (0.92-1.3) grew down 16 joints.


def teacher(x):
    """x [B, T] -> leaky follower, one tick late [B, T]"""
    y = torch.zeros_like(x); v = torch.zeros(x.shape[0])
    for t in range(x.shape[1]):
        y[:, t] = v; v = v + (x[:, t] - v) / RATE
    return y


def chain_run(st, x, n, noise=0.0):
    """n copies of the cell, cell k fed cell k-1's output one tick late (cell 0 fed x) -> outputs [B, T, n]; st built with batch B * n"""
    B, T = x.shape; h = st.zeros(B * n); prev = torch.zeros(B, n); out = []
    for t in range(T):
        inp = torch.cat([x[:, t:t + 1], prev[:, :-1]], 1).reshape(B * n)
        h, ar = st.step(h, torch.stack([inp, torch.zeros_like(inp)], 1)[:, None], noise); prev = ar[:, OUT, 0].reshape(B, n); out.append(prev)
    return torch.stack(out, 1)


def chain_teacher(x, n):
    ys, y = [], x
    for k in range(n): y = teacher(y); ys.append(y)
    return torch.stack(ys, -1)


@torch.no_grad()
def chain_score(p, m, rng, n=16, B=64, T=300):
    x = line(B, T, np.random.default_rng(4322)); y = chain_teacher(x, n); slots = [None if c == 'F' else p for c in LAY]
    st = PT.Strip(slots) if m == 1.0 else DN.DenseStrip(slots, m, True, rng); o = chain_run(st, x, n)
    e = torch.sqrt(((o[:, WARM + n:] - y[:, WARM + n:]) ** 2).mean((0, 1))); return dict(rmse_cell1=float(e[0]), rmse_cell8=float(e[7]), rmse_cell16=float(e[-1]))


def run(st, x, noise=0.0):
    h = st.zeros(x.shape[0]); out = []
    for t in range(x.shape[1]):
        h, ar = st.step(h, torch.stack([x[:, t], torch.zeros_like(x[:, t])], 1)[:, None], noise); out.append(ar[:, OUT, 0])
    return torch.stack(out, 1)


@torch.no_grad()
def score(p, m, rng, B=128, T=200):
    x = line(B, T, np.random.default_rng(4321)); y = teacher(x)
    st = PT.Strip([None if c == 'F' else p for c in LAY]) if m == 1.0 else DN.DenseStrip([None if c == 'F' else p for c in LAY], m, True, rng)
    o = run(st, x); e = torch.sqrt(((o[:, WARM:] - y[:, WARM:]) ** 2).mean()); g = torch.sqrt(((x[:, WARM:] - y[:, WARM:]) ** 2).mean())
    return dict(rmse=float(e), rmse_copy=float(g))                   # rmse_copy: what passing the input straight on would score


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 31); net = SC.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01 if not CHAIN else 0.003)
    t0 = time.time(); hist = []; name = f'follow{"_chain" if CHAIN else ""}_avg_s{SEED}'
    if CHAIN:                                                             # start from the v1 cell (stacking on the shelf)
        p0 = lib.load(f'follow_avg_s{SEED}'); r = torch.clamp(p0['r'], 1e-4, 1 - 1e-4); z = torch.clamp(p0['z'], 1e-4, 1 - 1e-4)
        with torch.no_grad():
            net.r_raw.copy_(torch.log(r / (1 - r))); net.th.copy_(p0['th']); net.z_raw.copy_(torch.log(z / (1 - z)))
            for k in ('B', 'G', 'A', 'base'): getattr(net, k).copy_(p0[k])
    for step in range(1, STEPS + 1):
        m = float(rng.choice(MS)); x = line(32 if not CHAIN else 16, 120, rng)
        st = DN.DenseStrip([None if c == 'F' else net.part() for c in LAY], m, True, rng)
        if CHAIN:
            n = int(rng.integers(2, CHAIN + 1)); y = chain_teacher(x, n); o = chain_run(st, x, n, PT.NOISE); loss = ((o[:, WARM + n:] - y[:, WARM + n:]) ** 2).mean()
        else:
            y = teacher(x); o = run(st, x, PT.NOISE); loss = ((o[:, WARM:] - y[:, WARM:]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'follow s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = {f'm{m:g}': dict(**score(p, m, np.random.default_rng(int(10 * m))), **chain_score(p, m, np.random.default_rng(int(10 * m) + 1))) for m in (0.5, 1.0, 2.0, 3.0)}
    print(f'{name}: {sc}', flush=True)
    meta = dict(kind='cell', job='follow', seed=SEED, port=dict(slots=LAY, out_slices=[OUT], fields=['(leading neighbour bend / BMAX, 0)'], outputs=['own bend target / BMAX'], lag=1),
                school=dict(script='library/follow_school.py', env=dict(SEED=SEED, STEPS=STEPS, RATE=RATE, OUT=OUT, CHAIN=CHAIN), steps=STEPS, start=f'follow_avg_s{SEED}' if CHAIN else 'random',
                            teacher=f'leaky follower y += (x - y) / {RATE:g}, one tick late; input bug/cord.line'),
                rule='averaged links (divided by density), density 0.5-3x per batch with jitter 0.05', scores=sc,
                ready=all(v['rmse'] < TOL for k, v in sc.items() if k != 'm0.5'),
                bar=f'RMSE to the teacher < {TOL} at 1x, 2x, 3x; in the bend board as good as the hand follow-the-leader rule (library/bendsteer.py ARM=leaky)',
                minutes=round((time.time() - t0) / 60, 1))
    lib.save(name, p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/follow_school_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
