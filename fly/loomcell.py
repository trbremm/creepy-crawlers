"""School 2 of the fruit fly (log 2026-12-09): the LOOM cell. How much of the cruise speed to keep, from how much of the eye the fruit fills.
Cell [F(loom), P, P] on the field port (as the shelf's number-to-angle cell). The field holds the looming sense (fly.loom_input: each eye
ring's mean brightness above the floor, adapted to the far level and x 12; a near fruit is wide, so the whole ring brightens). Output: x of slice 1's arrow = g, one tick
late, g = 1 beyond 10 cm, 0 at 1 cm, a ramp between (fly.brake_teacher). In the fly, g goes to the shelf's number-to-angle cell and two
opposite twist joins scale the eye's arrow by g (R(+phi) v + R(-phi) v = 2 cos(phi) v); the loom cell is the only new school.
Density rule: links averaged, density 0.5-3x per batch (after 300 steps at 1x), jitter 0.05.
  SEED=1 python fly/loomcell.py   -> library/parts/loom_avg_s1.{pt,json}, fly/results/loom_s1.json
Scenes: the fruit at a log-uniform distance 0.5-40 cm in a random direction, held or moved toward a new distance over 5-60 ticks."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sumcell as SU
import fly as F
DN, SC, PT, lib = SU.DN, SU.SC, SU.PT, SU.lib
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000'))
TAG = os.environ.get('TAG', '')
LAY, MS, MS_TEST, BAR = ['F', 'P', 'P'], SU.MS, SU.MS_TEST, 0.08


def scenes(B, T, rng):
    """-> inputs [B, T, 2], target g [B, T], distance [B, T]"""
    X = np.zeros((B, T, 2), np.float32); G = np.zeros((B, T), np.float32); D = np.zeros((B, T), np.float32)
    for b in range(B):
        t = 0; d = math.exp(rng.uniform(math.log(0.005), math.log(0.4))); u = rng.normal(size=3); u /= np.linalg.norm(u)
        while t < T:
            h = int(rng.integers(5, 61)); d1 = math.exp(rng.uniform(math.log(0.005), math.log(0.4))) if rng.random() < 0.7 else d
            u1 = rng.normal(size=3); u1 /= np.linalg.norm(u1)
            for k in range(min(h, T - t)):
                f = (k + 1) / h; dd = d + (d1 - d) * f; uu = u + (u1 - u) * f; uu /= np.linalg.norm(uu)
                X[b, t + k] = F.loom_input(F.ring_brightness(uu, dd, 'h') + 0.003 * rng.standard_normal(F.NOM), F.ring_brightness(uu, dd, 'v') + 0.003 * rng.standard_normal(F.NOM))
                G[b, t + k] = F.brake_teacher(dd); D[b, t + k] = dd
            t += h; d, u = d1, u1
    return torch.tensor(X), torch.tensor(G), torch.tensor(D)


def run(p, x, m=1.0, rng=None, noise=0.0):
    st = DN.DenseStrip([None, p, p], m, True, rng if rng is not None else np.random.default_rng(0)); h = st.zeros(x.shape[0]); out = []
    for t in range(x.shape[1]): h, ar = st.step(h, x[:, t][:, None], noise); out.append(ar[:, 1, 0])
    return torch.stack(out, 1)


def late(y): return torch.cat([y[:, :1], y[:, :-1]], 1)


@torch.no_grad()
def test(p):
    rows = {}
    for m in MS_TEST:
        e, en = [], []
        for dr in range(2):
            rng = np.random.default_rng(2000 * dr + int(10 * m)); x, g, d = scenes(96, 240, rng); o = run(p, x, m, rng); y = late(g); dl = late(d)
            e.append(float(torch.sqrt(((o - y)[:, 10:] ** 2).mean()))); nm = (dl[:, 10:] < 0.08)
            en.append(float(torch.sqrt(((o - y)[:, 10:][nm] ** 2).mean())))
        rows[f'm{m:g}'] = round(float(np.mean(e)), 4); rows[f'm{m:g}_near'] = round(float(np.mean(en)), 4)
    return rows


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 202); net = SC.Part(SEED)
    opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, 1e-3); hist = []; t0 = time.time()
    pool = [scenes(32, 80, rng) for _ in range(60)]                              # scenes are numpy-slow: a pool, reused
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= 300 else float(rng.choice(MS)); x, g, _ = pool[int(rng.integers(len(pool)))]
        o = run(net.part(), x, m, rng, PT.NOISE); loss = ((o - late(g))[:, 3:] ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'loom s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = test(p); print(f'loom s{SEED} test {sc}', flush=True)
    ready = all(sc[f'm{m:g}'] <= BAR for m in (1.0, 2.0, 3.0))
    meta = dict(kind='cell', job='loom', seed=SEED, rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05',
                runtime='library/density.py DenseStrip(norm=True) (= port.Strip at m = 1)',
                port=dict(slots=LAY, out_slices=[1], out_code='dip (x)', fields=['(loom horizontal ring, loom up-down ring): fly/fly.py loom_input'], outputs=['g: share of cruise speed to keep']),
                school=dict(script='fly/loomcell.py', env=dict(SEED=SEED), steps=STEPS, teacher='g = clip((d - 1 cm) / 9 cm, 0, 1), one tick late; fruit 0.5-40 cm, any direction'),
                scores=sc, ready=ready, bar=f'RMSE <= {BAR} against g at 1x-3x, 240-tick scenes', minutes=round((time.time() - t0) / 60, 1), log='log/2026-12-09 (landing school)')
    lib.save(f'loom_avg{TAG}_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/loom{TAG}_s{SEED}.json', 'w'), indent=1)
    print(f'loom_avg{TAG}_s{SEED}: ready {ready} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()
