"""Leg layer, school 1 (log 2026-12-09 leg layer): the SWING TIMER, a slow cell. Each leg must know how long it has been in swing (the hand
rule used a global timer: TMIN refractory, TMAX timeout, knee lift time). The shelf HOLD cell was tried as that clock and fails: after a
one-tick pulse it peaks at 0.1-0.3 and fades in ~20 ticks, not 0.97/tick (3 seeds, log). So a new cell is schooled:
  input  field slice 0: (flag, 0), flag = 1 while the leg swings, 0 in stance (held, not a pulse)
  output slice 1 arrow x = y = 1 - DEC^n, n = leg ticks since the flag came on; 0 while the flag is off. One tick late (port lag).
The leg layer ticks every 10 ms (biped/brain.py LEGTICK), so with DEC = 0.985 the hand rule's 0.30 s / 0.37 s / 0.64 s are y = .36 / .43 / .62.
Cell [F, P, P] (as the loom cell); averaged links, density 0.5-3x per batch after 300 steps at 1x, jitter 0.05.
  SEED=1 python biped/timer_school.py   -> library/parts/timer_avg_s1.{pt,json}, biped/results/timer_s1.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'fly'))
import sumcell as SU
DN, SC, PT, lib = SU.DN, SU.SC, SU.PT, SU.lib
SEED, STEPS, DEC, TAG = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '2500')), float(os.environ.get('DEC', '0.985')), os.environ.get('TAG', '')
LAY, MS, MS_TEST, BAR, T = ['F', 'P', 'P'], SU.MS, SU.MS_TEST, 0.06, int(os.environ.get('T', '160'))


def seqs(B, T, rng):
    X = np.zeros((B, T, 2), np.float32); Y = np.zeros((B, T), np.float32)
    for b in range(B):
        t, on = 0, rng.random() < 0.5
        while t < T:
            h = int(rng.integers(5, 91)); k = np.arange(min(h, T - t))
            if on: X[b, t:t + len(k), 0] = 1.0; Y[b, t:t + len(k)] = 1 - DEC ** (k + 1)
            t += h; on = not on
    return torch.tensor(X), torch.tensor(Y)


def run(p, x, m=1.0, rng=None, noise=0.0):
    st = DN.DenseStrip([None, p, p], m, True, rng if rng is not None else np.random.default_rng(0)); h = st.zeros(x.shape[0]); out = []
    for t in range(x.shape[1]): h, ar = st.step(h, x[:, t][:, None], noise); out.append(ar[:, 1, 0])
    return torch.stack(out, 1)


def late(y): return torch.cat([y[:, :1], y[:, :-1]], 1)


@torch.no_grad()
def test(p):
    rows = {}
    for m in MS_TEST:
        e = []
        for dr in range(2):
            rng = np.random.default_rng(3000 * dr + int(10 * m)); x, y = seqs(96, 300, rng); o = run(p, x, m, rng); e.append(float(torch.sqrt(((o - late(y))[:, 5:] ** 2).mean())))
        rows[f'm{m:g}'] = round(float(np.mean(e)), 4)
    # the crossing times the leg layer uses: ticks for y to reach .36 / .43 / .62 after a long off, against 30 / 37 / 64
    rng = np.random.default_rng(5); x = torch.zeros(1, 200, 2); x[0, 20:, 0] = 1.0
    for m in MS_TEST:
        o = run(p, x, m, rng)[0, 20:].numpy(); rows[f'cross_m{m:g}'] = [int(np.argmax(o > c)) if (o > c).any() else -1 for c in (0.36, 0.43, 0.62)]
    return rows


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 303); net = SC.Part(SEED)
    opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, 1e-3); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= 300 else float(rng.choice(MS)); x, y = seqs(32, T, rng)
        o = run(net.part(), x, m, rng, PT.NOISE); loss = ((o - late(y))[:, 3:] ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'timer s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = test(p); print(f'timer s{SEED} test {sc}', flush=True)
    ready = all(sc[f'm{m:g}'] <= BAR for m in (1.0, 2.0, 3.0))
    meta = dict(kind='cell', job='timer', seed=SEED, rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05',
                runtime='library/density.py DenseStrip(norm=True) (= port.Strip at m = 1)',
                port=dict(slots=LAY, out_slices=[1], out_code='dip (x)', fields=['(flag, 0): 1 while on'], outputs=[f'y = 1 - {DEC}^n, n ticks since the flag came on; 0 while off']),
                school=dict(script='biped/timer_school.py', env=dict(SEED=SEED, DEC=DEC, T=T), steps=STEPS, teacher='y one tick late; on/off stretches 5-90 ticks'),
                scores=sc, ready=ready, bar=f'RMSE <= {BAR} at 1x-3x, 300-tick sequences', minutes=round((time.time() - t0) / 60, 1), log='log/2026-12-09 (biped leg layer)')
    lib.save(f'timer_avg{TAG}_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/timer{TAG}_s{SEED}.json', 'w'), indent=1)
    print(f'timer_avg{TAG}_s{SEED}: ready {ready} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()
