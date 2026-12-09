"""The SELECTOR school (log 2026-12-09, decision volume): the first decision part. Drives in, gates out.
Cell [F(hunger, fatigue), P, F(fear, held)] on the field port; slice 1's whole arrow = (g_flee, g_rest) of the hand selector
(decide/choose.py teacher), one tick late. Averaged links, density 0.5-3x per batch from step 300 (owner rule), jitter 0.05.
Inputs: half the batches are drive sequences RECORDED in meadows (decide/meadow.py, training worlds 100-399) under three drivers (hand
selector, blend, random slow gates) so the part sees the states the board really gives; half are SYNTHETIC drive lines (slow ramps,
meals, fear spikes that decay like the hold, the rest latch on fatigue), so it also covers states the meadows rarely give.
  SEED=1 python decide/select_school.py   -> library/parts/select_avg_s1.{pt,json}, decide/results/select_s1.json
Test: RMSE and choice agreement (gate > 0.5 on the same side as the teacher's, where the teacher is > .1 from 0.5) at 0.5x, 1x, 2x, 3x,
on recorded drives from fresh worlds (9000+) and fresh synthetic lines. Bar: RMSE <= 0.08 and agreement >= 0.95 at 1x-3x."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import density as DN, school as SC, port as PT, lib
import meadow as WD, choose as CH
DN.KEEP_HEAR = False
JOB = os.environ.get('JOB', 'both')              # both: (g_flee, g_rest) as one whole arrow (v1, fails); flee / rest: one gate as the arrow's x (dip code)
SEED, STEPS, BAR_RMSE, BAR_AGREE = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), 0.08, 0.95
MS, MS_TEST, TAG = [float(x) for x in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')], [0.5, 1.0, 2.0, 3.0], os.environ.get('TAG', '')
CURR = int(os.environ.get('CURR', '300'))           # steps at density 1 first (v2: 1,000, then 1x-3x only, the KEEP recipe for precision cells)
os.makedirs(f'{HERE}/results', exist_ok=True)


class RandGates:
    """a driver for recording: slow random gates (so the recorded drives cover fleeing, resting and foraging at odd times)"""
    def __init__(self, seed): self.rng = np.random.default_rng(seed)
    def reset(self, W): self.b = CH.Brain('hand', 1, exact_eyes=True); self.b.reset(W); self.g = self.rng.uniform(0, 1, (W, 2)); self.last = {}
    def step(self, o):
        W = len(o['hunger']); ch = self.rng.random(W) < 0.02; self.g[ch] = self.rng.uniform(0, 1, (ch.sum(), 2))
        a, s = self.b.step(o); vF = self.b.vf + np.array([CH.EXPLORE, 0.0]); vX = -self.b.vd
        self.last = self.b.last; return vF + self.g[:, :1] * (vX - vF), 1 - self.g[:, 1]


def record(seeds, driver):
    """drives the board would hand the selector: [W, T, 4] = hunger, fatigue, fear, held (fear from the shelf hold on the shelf eye)"""
    b = CH.Brain('hand', 1) if driver == 'hand' else CH.Brain('blend', 1) if driver == 'blend' else RandGates(seeds[0])
    m = WD.Meadow(seeds); b.reset(m.W); X = []
    for k in range(int(WD.SECS / WD.DT)):
        o = m.obs(); a, s = b.step(o); L = b.last
        X.append(np.stack([o['hunger'], o['fatigue'], L['fear'], L['held']], 1) * m.alive[:, None]); m.step(a, s)
    return np.stack(X, 1).astype(np.float32)


def synth(B, T, rng):
    """synthetic drive lines [B, T, 4]"""
    X = np.zeros((B, T, 4), np.float32)
    for i in range(B):
        h, f, fe, held = rng.uniform(0, 1), rng.uniform(0, 1), 0.0, 0.0; dh, df = rng.uniform(0.001, 0.006), rng.uniform(-0.01, 0.01)
        for t in range(T):
            h = min(1.0, h + dh)
            if rng.random() < 0.015: h = max(0.0, h - rng.uniform(0.2, 0.5))
            if rng.random() < 0.02: df = rng.uniform(-0.012, 0.01)
            f = float(np.clip(f + df, 0, 1)); held = 1.0 if f > CH.LATCH_ON else 0.0 if f < CH.LATCH_OFF else held
            if rng.random() < 0.02: fe = max(fe, rng.uniform(0.1, 1.1))
            fe *= 0.97; X[i, t] = (h, f, fe, held)
    return X


def fields(X):
    X = torch.as_tensor(X); return torch.stack([X[..., :2], X[..., 2:]], 2)                # [B, T, 2 fields, 2]


def target(X):
    gf, gr = CH.teacher(X[..., 0], X[..., 1], X[..., 2], X[..., 3]); y = torch.tensor(np.stack([gf, gr], -1), dtype=torch.float32)
    y = torch.cat([y[:, :1], y[:, :-1]], 1)                                                    # one tick late (the port lag)
    return y if JOB == 'both' else y[..., [0 if JOB == 'flee' else 1]]


def run(p, X, m=1.0, rng=None, noise=0.0):
    st = DN.DenseStrip([None if s == 'F' else p for s in CH.LAY], m, True, rng if rng is not None else np.random.default_rng(0))
    f = fields(X); h = st.zeros(f.shape[0]); out = []
    for t in range(f.shape[1]):
        h, ar = st.step(h, f[:, t], noise); out.append(ar[:, CH.OUT] if JOB == 'both' else ar[:, CH.OUT, :1])
    return torch.stack(out, 1)


def windows(R, B, T, rng):
    i = rng.integers(0, R.shape[0], B); t0 = rng.integers(0, R.shape[1] - T, B); return np.stack([R[a, b:b + T] for a, b in zip(i, t0)])


@torch.no_grad()
def test(p, rec):
    rows = {}
    for m in MS_TEST:
        for src in ('rec', 'syn'):
            rs, ag = [], []
            for dr in range(2):
                rng = np.random.default_rng(700 + 31 * dr + int(10 * m))
                X = rec[:, :600] if src == 'rec' else synth(128, 600, rng)
                o = run(p, X, m, rng); y = target(X); e = (o - y)[:, 5:]
                rs.append(float(torch.sqrt((e ** 2).mean()))); k = (y[:, 5:] - 0.5).abs() > 0.1; ag.append(float(((o[:, 5:] > 0.5) == (y[:, 5:] > 0.5))[k].float().mean()))
            rows[f'm{m:g}_{src}'] = dict(rmse=round(float(np.mean(rs)), 4), agree=round(float(np.mean(ag)), 4))
    return rows


def main():
    t0 = time.time(); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 202)
    R = np.concatenate([record(list(range(100 + 64 * j, 164 + 64 * j)), d) for j, d in enumerate(['hand', 'blend', 'rand'])], 0)
    R = R[R[:, :, 0].max(1) > 0]                                                                # worlds that ran
    print(f'{JOB} recorded {R.shape} {time.time() - t0:.0f}s', flush=True)
    net = SC.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, 1e-3); hist = []
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice(MS))
        X = windows(R, 32, 100, rng) if step % 2 else synth(32, 100, rng)
        o = run(net.part(), X, m, rng, PT.NOISE); loss = ((o - target(X))[:, 3:] ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'select s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); rec = record(list(range(9000, 9064)), 'hand'); sc = test(p, rec); print(f'select s{SEED} test {json.dumps(sc)}', flush=True)
    ready = all(v['rmse'] <= BAR_RMSE and v['agree'] >= BAR_AGREE for k, v in sc.items() if not k.startswith('m0.5'))
    meta = dict(kind='cell', job='select' if JOB == 'both' else f'gate_{JOB}', seed=SEED, rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05 (300 steps at 1x first)',
                port=dict(slots=CH.LAY, out_slices=[CH.OUT], out_code='whole arrow' if JOB == 'both' else 'dip (x)', fields=['(hunger, fatigue)', '(fear, held)'], outputs=['(g_flee, g_rest)'] if JOB == 'both' else [f'g_{JOB}']),
                scaffolds=dict(hunger='1 - energy (hand)', fatigue='body fatigue (hand)', fear='shelf hold_d97_avg_s1 on the shelf eye (a part)', held='rest latch on fatigue .75 / .15 (hand; memory scaffold)'),
                school=dict(script='decide/select_school.py', env=dict(SEED=SEED, STEPS=STEPS, TAG=TAG, JOB=JOB, MS=MS, CURR=CURR), teacher='decide/choose.py teacher (sums in sigmoids), one tick late',
                            inputs='half recorded meadow drives (hand / blend / random-gate drivers, worlds 100-291), half synthetic lines'),
                scores=sc, ready=ready, bar=f'RMSE <= {BAR_RMSE} and choice agreement >= {BAR_AGREE} at 1x-3x, recorded (fresh worlds 9000+) and synthetic',
                minutes=round((time.time() - t0) / 60, 1))
    nm = ('select' if JOB == 'both' else f'gate_{JOB}') + TAG
    lib.save(f'{nm}_avg_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/{nm}_s{SEED}.json', 'w'), indent=1)
    print(f'{nm}_avg_s{SEED}: ready {ready} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()
