"""The EVENT school (log 2026-12-13, thread "Replace handwritten parts with trained ones"): a pulse stretcher. A brief signed event on the
field slice (1-3 ticks, size .3-1, sign + or -) becomes a clean write: arrow x = sign of the event for HOLD ticks after its onset, 0 otherwise.
Why: the compare part (library/compare_school.py) settles in ~3 ticks, so a 1-tick event barely moves it; a one-shot timer built from it set
and reset the ring bit on 0-100% of meals by seed (log 2026-12-12 22:44, step b). The ring bit takes a write after >= 2 ticks at |c| >= .4
and ignores |c| <= .15, so the bar is set by that consumer.
Cell [F] + [P] * NP on the field port, field = (GIN x e, 0); last slice's arrow x = the write, LAG ticks late (one per part slice).
Averaged links, density 0.5-3x per batch after CURR steps at 1x (owner rule), jitter 0.05, port noise. Small background noise (|e| <= .1) and
slow drifts (|e| <= .1) must give no write. Events can arrive while a write is still on (it restarts).
  NP=1 GIN=1 SEED=1 python library/event_school.py -> library/parts/event_p<NP>g<GIN>_avg_s<seed>.{pt,json}, library/results/event_*.json
Test at 0.5x, 1x, 2x, 3x (2 fresh draws each, 128 lines x 400 ticks):
  caught  share of events whose write reaches |x| >= .4 with the right sign for >= 2 ticks within HOLD + 1 ticks of onset (+ LAG)
  quiet   share of ticks more than HOLD + 3 ticks after any event where |x| <= .15
Bar (1x-3x): caught >= .98 and quiet >= .98."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import density as DN, school as SC, port as PT, lib
DN.KEEP_HEAR = False
SEED, STEPS, CURR = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), int(os.environ.get('CURR', '300'))
NP, GIN, HOLD, TAG = int(os.environ.get('NP', '1')), float(os.environ.get('GIN', '1')), int(os.environ.get('HOLD', '3')), os.environ.get('TAG', '')
LAG = NP
MS, MS_TEST = [float(x) for x in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')], [0.5, 1.0, 2.0, 3.0]
LAY, OUT, BAR = ['F'] + ['P'] * NP, NP, 0.98
os.makedirs(f'{HERE}/results', exist_ok=True)


def lines(B, T, rng, rate=0.03):
    """event lines: e [B, T] (background noise and drift, signed pulses of 1-3 ticks) and target y [B, T] (sign for HOLD ticks from onset),
    onsets [B, T] (sign at the onset tick)"""
    e = np.zeros((B, T), np.float32); y = np.zeros((B, T), np.float32); on = np.zeros((B, T), np.float32)
    for b in range(B):
        drift = 0.0
        for t in range(T):
            if rng.random() < 0.02: drift = rng.uniform(-0.1, 0.1)
            e[b, t] = drift + rng.uniform(-0.05, 0.05)
        t = int(rng.integers(3, 20))
        while t < T:
            sg = rng.choice([-1.0, 1.0]); w = int(rng.integers(1, 4)); a = rng.uniform(0.3, 1.0)
            e[b, t:t + w] = sg * a; on[b, t] = sg; y[b, t:t + HOLD] = sg
            t += int(rng.integers(2, 40)) if rng.random() < rate * 10 else int(rng.integers(HOLD + 4, 60))
    return e, y, on


def target(y):
    y = torch.as_tensor(y); return torch.cat([y[:, :1].expand(-1, LAG) * 0, y[:, :-LAG]], 1)


def run(p, e, m=1.0, rng=None, noise=0.0, gin=GIN):
    st = DN.DenseStrip([None if s == 'F' else p for s in LAY], m, True, rng if rng is not None else np.random.default_rng(0))
    e = torch.as_tensor(e, dtype=torch.float32); f = torch.stack([gin * e, torch.zeros_like(e)], -1)[:, :, None]; h = st.zeros(e.shape[0]); out = []
    for t in range(e.shape[1]):
        h, ar = st.step(h, f[:, t], noise); out.append(ar[:, OUT, 0])
    return torch.stack(out, 1)


class Event:
    """one frozen event cell on W lanes: step(e) -> write x [W] (LAG ticks late)"""
    def __init__(self, name, W, m=1.0, rng=None):
        meta = lib.meta(name); p = lib.load(name); self.gin = meta['port']['gain']; lay = meta['port']['slots']; self.out = meta['port']['out_slices'][0]
        self.st = DN.DenseStrip([None if s == 'F' else p for s in lay], m, True, rng if rng is not None else np.random.default_rng(0)); self.h = self.st.zeros(W)
    @torch.no_grad()
    def step(self, e):
        e = torch.as_tensor(np.asarray(e), dtype=torch.float32); self.h, ar = self.st.step(self.h, torch.stack([self.gin * e, torch.zeros_like(e)], 1)[:, None])
        return ar[:, self.out, 0].numpy()


@torch.no_grad()
def test(p):
    rows = {}
    for m in MS_TEST:
        cs, qs = [], []
        for dr in range(2):
            rng = np.random.default_rng(800 + 31 * dr + int(10 * m)); e, y, on = lines(128, 400, rng)
            x = run(p, e, m, rng).numpy(); B, T = x.shape; caught = []; quiet = np.ones((B, T), bool)
            for b in range(B):
                for t in np.nonzero(on[b])[0]:
                    sg = on[b, t]; w = x[b, t + LAG:t + LAG + HOLD + 1] * sg; caught.append((w >= 0.4).sum() >= 2)
                    quiet[b, max(0, t - 1):t + LAG + HOLD + 3] = False
            quiet[:, :5] = False; cs.append(float(np.mean(caught))); qs.append(float((np.abs(x) <= 0.15)[quiet].mean()))
        rows[f'm{m:g}'] = dict(caught=round(float(np.mean(cs)), 4), quiet=round(float(np.mean(qs)), 4))
    return rows


def main():
    t0 = time.time(); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 606)
    net = SC.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, 1e-3); hist = []
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice(MS))
        e, y, _ = lines(32, 100, rng); o = run(net.part(), e, m, rng, PT.NOISE); loss = ((o - target(y))[:, 3:] ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'event s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = test(p); print(f'event s{SEED} test {json.dumps(sc)}', flush=True)
    passes = all(v['caught'] >= BAR and v['quiet'] >= BAR for k, v in sc.items() if k != 'm0.5')
    meta = dict(kind='cell', job='event', seed=SEED, made_of='volume', rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05 (300 steps at 1x first)',
                port=dict(slots=LAY, out_slices=[OUT], out_code='dip (x)', fields=['(GIN x e, 0)'], outputs=[f'sign of a brief event for {HOLD} ticks from onset, {LAG} tick(s) late'], gain=GIN, lag=LAG, hold=HOLD),
                scaffolds=dict(), school=dict(script='library/event_school.py', env=dict(SEED=SEED, STEPS=STEPS, TAG=TAG, MS=MS, CURR=CURR, NP=NP, GIN=GIN, HOLD=HOLD),
                teacher=f'sign of the event for {HOLD} ticks from onset', inputs='signed pulses of 1-3 ticks, size .3-1, over noise and drift up to .1'),
                scores=sc, ready=False, passes_bar=passes, bar=f'caught >= {BAR} and quiet >= {BAR} at 1x-3x',
                note='not ready until a verification pool lead is verified by another agent (AGENTS.md)', minutes=round((time.time() - t0) / 60, 1))
    nm = f'event_p{NP}g{GIN:g}{TAG}'
    lib.save(f'{nm}_avg_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/{nm}_s{SEED}.json', 'w'), indent=1)
    print(f'{nm}_avg_s{SEED}: passes bar {passes} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()
