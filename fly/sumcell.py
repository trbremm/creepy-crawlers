"""School 1 of the fruit fly (log 2026-12-08 23:32): the ARROW ADDER. A generic field-port cell [F(a), P, F(b)] whose slice-1 arrow is a + b,
one tick late (the port lag). Both arrows are whole 2-D arrows (any direction). A difference a - b is the same part with a half-turn seam on
the second join (b -> -b), so it is not trained separately.
Density rule (owner 12-08): links averaged (divided by the density m), every batch at a new density m in 0.5-3 with copies jittered 0.05.
  SEED=1 python fly/sumcell.py        -> library/parts/sum_avg_s1.{pt,json}, fly/results/sum_s1.json
Tests: RMSE against a + b one tick late, at m = 0.5, 1, 2, 3 (jittered, 2 draws), and with the half-turn seam (a - b)."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library')
for p in (LIB, os.path.join(HERE, '..', 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import port as PT, density as DN, school as SC, lib
DN.KEEP_HEAR = False
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000'))
LAY, OUT, MS, MS_TEST, BAR = ['F', 'P', 'F'], 1, [0.5, 0.75, 1.0, 2.0, 3.0], [0.5, 1.0, 2.0, 3.0], 0.06
os.makedirs(f'{HERE}/results', exist_ok=True)


def arrows_seq(B, T, rng, amax=0.5):
    """piecewise arrows: random direction, magnitude 0-amax, held 3-30 ticks, half of the stretches drifting (turning and growing)"""
    out = np.zeros((B, T, 2), np.float32)
    for b in range(B):
        t = 0
        while t < T:
            h = int(rng.integers(3, 31)); a0, r0 = rng.uniform(-np.pi, np.pi), rng.uniform(0, amax)
            if rng.random() < 0.5: wa, wr = rng.uniform(-0.15, 0.15), rng.uniform(-0.02, 0.02)
            else: wa = wr = 0.0
            k = np.arange(min(h, T - t)); a = a0 + wa * k; r = np.clip(r0 + wr * k, 0, amax)
            out[b, t:t + len(k)] = np.stack([r * np.cos(a), r * np.sin(a)], 1); t += h
    return torch.tensor(out)


def run(p, a, b, m=1.0, rng=None, sign=1.0, noise=0.0):
    """a, b [B, T, 2] -> slice-1 arrow [B, T, 2]; m = density (averaged links), sign -1 = half-turn seam on b"""
    st = DN.DenseStrip([None, p, None], m, True, rng if rng is not None else np.random.default_rng(0)); h = st.zeros(a.shape[0]); out = []
    for t in range(a.shape[1]):
        h, ar = st.step(h, torch.stack([a[:, t], sign * b[:, t]], 1), noise); out.append(ar[:, OUT])
    return torch.stack(out, 1)


def late(y): return torch.cat([y[:, :1], y[:, :-1]], 1)


@torch.no_grad()
def test(p):
    rows = {}
    for m in MS_TEST:
        for sign in (1.0, -1.0):
            e = []
            for dr in range(2):
                rng = np.random.default_rng(1000 * dr + int(10 * m) + (5 if sign < 0 else 0)); a, b = arrows_seq(128, 300, rng), arrows_seq(128, 300, rng)
                o = run(p, a, b, m, rng, sign); y = late(a + sign * b); e.append(float(torch.sqrt(((o - y)[:, 10:] ** 2).sum(-1).mean())))
            rows[f"m{m:g}_{'sum' if sign > 0 else 'diff'}"] = round(float(np.mean(e)), 4)
    return rows


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 101); net = SC.Part(SEED)
    opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, 1e-3); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= 300 else float(rng.choice(MS)); sign = float(rng.choice([1.0, -1.0]))
        a, b = arrows_seq(32, 80, rng), arrows_seq(32, 80, rng); y = late(a + sign * b)
        o = run(net.part(), a, b, m, rng, sign, PT.NOISE); loss = ((o - y)[:, 3:] ** 2).sum(-1).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'sum s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = test(p); print(f'sum s{SEED} test {sc}', flush=True)
    ready = all(v <= BAR for k, v in sc.items() if not k.startswith('m0.5'))
    meta = dict(kind='cell', job='sum', seed=SEED, rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05',
                runtime='library/density.py DenseStrip(norm=True) (= port.Strip at m = 1)',
                port=dict(slots=LAY, out_slices=[OUT], out_code='whole arrow', fields=['arrow a', 'arrow b (half-turn seam: -b)'], outputs=['a + b (or a - b)']),
                school=dict(script='fly/sumcell.py', env=dict(SEED=SEED), steps=STEPS, teacher='a + b (and a - b through a half-turn seam), one tick late; arrows |.| <= 0.5, any direction'),
                scores=sc, ready=ready, bar=f'RMSE <= {BAR} (arrow length error) at 1x-3x, sum and difference, 300-tick sequences', minutes=round((time.time() - t0) / 60, 1),
                log='log/2026-12-08/2332 (design)')
    lib.save(f'sum_avg_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/sum_s{SEED}.json', 'w'), indent=1)
    print(f'sum_avg_s{SEED}: ready {ready} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()
