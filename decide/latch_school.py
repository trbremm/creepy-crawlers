"""The WINDOW school (log 2026-12-12 21:34, thread "Replace handwritten parts with trained ones"): the rest latch's set/reset comparators
as a trained cell, so the meadow's `held` input comes from parts only (window cell -> frozen ring bit bit_ring_b4_s2).
Cell [F, P] on the field port: field slice = (level, 0); slice 1's arrow x = write command c, one tick late:
  c = +1 while level > LATCH_ON (.75), -1 while level < LATCH_OFF (.15), 0 between (decide/choose.py BitLatch.comparators, the hand rule).
The ring bit takes a write after >= 2 ticks at |c| >= .4 and ignores |c| <= .15, so those are the bars.
Averaged links, density 0.5-3x per batch after CURR steps at 1x (owner rule), jitter 0.05, port noise.
Inputs: half recorded meadow fatigue (decide/select_school.record, training worlds 100-291, hand / blend / random-gate drivers), half
synthetic lines (ramps, plateaus, jumps at any time, so the cell must follow its current input).
  SEED=1 python decide/latch_school.py -> library/parts/window_avg_s<seed>.{pt,json}, decide/results/window_s<seed>.json
Test at 0.5x, 1x, 2x, 3x (2 draws each) on recorded fatigue from fresh worlds 9000-9063 and fresh synthetic lines:
  zone   share of ticks (level > .03 from a threshold) with |c| >= .4 and the right sign outside the window, |c| <= .15 inside it
  latch  share of ticks where cell + frozen bit gives the same held (> .5) as the hand latch (after 10 ticks, 3 ticks' grace at changes;
         the bit with the hand comparators scores .981-.986 here at 0.5x-3x, its ceiling)
  vs_bit share of ticks with the same held as the bit driven by the hand comparators (the arm it replaces), same tick
Bar (1x-3x): zone >= .98 and latch >= .97."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import density as DN, school as SC, port as PT, lib
import choose as CH, select_school as SS
DN.KEEP_HEAR = False
SEED, STEPS, CURR = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), int(os.environ.get('CURR', '300'))
MS, MS_TEST, TAG = [float(x) for x in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')], [0.5, 1.0, 2.0, 3.0], os.environ.get('TAG', '')
NP, GIN = int(os.environ.get('NP', '1')), float(os.environ.get('GIN', '1'))   # part slices in a row (same part), input gain on the field (wiring)
LAY, OUT, LAG, BAR_ZONE, BAR_LATCH, MARGIN = ['F'] + ['P'] * NP, NP, int(os.environ.get('LAG', str(NP))), 0.98, 0.97, 0.03
os.makedirs(f'{HERE}/results', exist_ok=True)


def target(L):
    L = torch.as_tensor(L); c = (L > CH.LATCH_ON).float() - (L < CH.LATCH_OFF).float()
    return torch.cat([c[:, :1].expand(-1, LAG), c[:, :-LAG]], 1)              # LAG ticks late (one per part slice: the port lag)


def run(p, L, m=1.0, rng=None, noise=0.0):
    """L [B, T] levels -> c [B, T] (arrow x of the out slice)"""
    st = DN.DenseStrip([None if s == 'F' else p for s in LAY], m, True, rng if rng is not None else np.random.default_rng(0))
    L = torch.as_tensor(L, dtype=torch.float32); f = torch.stack([GIN * L, torch.zeros_like(L)], -1)[:, :, None]; h = st.zeros(L.shape[0]); out = []
    for t in range(L.shape[1]):
        h, ar = st.step(h, f[:, t], noise); out.append(ar[:, OUT, 0])
    return torch.stack(out, 1)


def synth(B, T, rng):
    """synthetic level lines [B, T]: slow drifts with random turns, plateaus, sudden jumps (late changes), clipped to [0, 1]"""
    X = np.zeros((B, T), np.float32)
    for i in range(B):
        f, df = rng.uniform(0, 1), rng.uniform(-0.02, 0.02)
        for t in range(T):
            r = rng.random()
            if r < 0.03: df = rng.uniform(-0.02, 0.02)
            elif r < 0.04: df = 0.0                                           # plateau
            elif r < 0.05: f = rng.uniform(0, 1)                              # jump
            f = float(np.clip(f + df, 0, 1)); X[i, t] = f
    return X


def windows(R, B, T, rng):
    i = rng.integers(0, R.shape[0], B); t0 = rng.integers(0, R.shape[1] - T, B); return np.stack([R[a, b:b + T] for a, b in zip(i, t0)])


def hand_latch(L):
    v = np.zeros(L.shape[0]); out = []
    for t in range(L.shape[1]):
        v = np.where(L[:, t] > CH.LATCH_ON, 1.0, np.where(L[:, t] < CH.LATCH_OFF, 0.0, v)); out.append(v.copy())
    return np.stack(out, 1)


def cell_latch(name_or_part, L, m, rng):
    """cell + frozen ring bit, exactly as the meadow board runs it (decide/choose.py WindowLatch)"""
    W = L.shape[0]; wl = CH.WindowLatch.__new__(CH.WindowLatch); CH.BitLatch.__init__(wl, W, m, rng)
    if isinstance(name_or_part, str): wl.cell = CH.Cell(name_or_part, W, m, rng)
    else: wl.cell = CH.Cell(None, W, m, rng, part=name_or_part); wl.cell.lay, wl.cell.outs, wl.gin = LAY, [OUT], GIN; wl.cell.st = DN.DenseStrip([None if s == 'F' else name_or_part for s in LAY], m, True, rng); wl.cell.h = wl.cell.st.zeros(W)
    return np.stack([wl.step(L[:, t]) for t in range(L.shape[1])], 1)


@torch.no_grad()
def test(p, rec):
    rows = {}
    for m in MS_TEST:
        for src in ('rec', 'syn'):
            zs, ls, vb = [], [], []
            for dr in range(2):
                rng = np.random.default_rng(700 + 31 * dr + int(10 * m))
                L = rec[:, :600] if src == 'rec' else synth(128, 600, rng)
                c = run(p, L, m, rng).numpy(); y = target(L).numpy(); Lp = np.concatenate([np.repeat(L[:, :1], LAG, 1), L[:, :-LAG]], 1)
                k = (np.abs(Lp - CH.LATCH_ON) > MARGIN) & (np.abs(Lp - CH.LATCH_OFF) > MARGIN); k[:, :5] = False
                ok = np.where(y > 0, c >= 0.4, np.where(y < 0, c <= -0.4, np.abs(c) <= 0.15)); zs.append(float(ok[k].mean()))
                hl = hand_latch(L); cl = cell_latch(p, L, m, np.random.default_rng(900 + dr + int(10 * m)))
                # the board's held is one tick late (port) and the bit needs 2 ticks to take a write: compare with 3 ticks of grace at changes
                agree = (cl[:, 10:] > 0.5) == (hl[:, 10:] > 0.5)
                for g in range(1, 4): agree |= (cl[:, 10:] > 0.5) == (hl[:, 10 - g:-g] > 0.5)
                ls.append(float(agree.mean()))
                b = CH.BitLatch(L.shape[0], m, np.random.default_rng(900 + dr + int(10 * m))); bl = np.stack([b.step(L[:, t]) for t in range(L.shape[1])], 1)
                vb.append(float(((cl[:, 10:] > 0.5) == (bl[:, 10:] > 0.5)).mean()))     # same tick as the bit with the hand comparators
            rows[f'm{m:g}_{src}'] = dict(zone=round(float(np.mean(zs)), 4), latch=round(float(np.mean(ls)), 4), vs_bit=round(float(np.mean(vb)), 4))
    return rows


def main():
    t0 = time.time(); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 404)
    R = np.concatenate([SS.record(list(range(100 + 64 * j, 164 + 64 * j)), d) for j, d in enumerate(['hand', 'blend', 'rand'])], 0)
    R = R[R[:, :, 0].max(1) > 0][..., 1]                                       # fatigue of worlds that ran
    print(f'window s{SEED} recorded {R.shape} {time.time() - t0:.0f}s', flush=True)
    net = SC.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, 1e-3); hist = []
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice(MS))
        L = windows(R, 32, 100, rng) if step % 2 else synth(32, 100, rng)
        o = run(net.part(), L, m, rng, PT.NOISE); loss = ((o - target(L))[:, 3:] ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'window s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); rec = SS.record(list(range(9000, 9064)), 'hand')[..., 1]; sc = test(p, rec); print(f'window s{SEED} test {json.dumps(sc)}', flush=True)
    ready = all(v['zone'] >= BAR_ZONE and v['latch'] >= BAR_LATCH for k, v in sc.items() if not k.startswith('m0.5'))
    meta = dict(kind='cell', job='window', seed=SEED, rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05 (300 steps at 1x first)',
                port=dict(slots=LAY, out_slices=[OUT], out_code='dip (x)', fields=['(GIN x level, 0)'], gain=GIN, lag=LAG, outputs=['c: +1 above .75, -1 below .15, 0 between (a write into the ring bit)']),
                scaffolds=dict(level='fatigue: the body\'s fatigue or the two-way chain count (decide/integrator.py)', power_on='bit reset c = -1 for 3 ticks at birth (hand; birth state)'),
                school=dict(script='decide/latch_school.py', env=dict(SEED=SEED, STEPS=STEPS, TAG=TAG, MS=MS, CURR=CURR, NP=NP, GIN=GIN, LAG=LAG), teacher='decide/choose.py BitLatch.comparators (hand set/reset), one tick late',
                            inputs='half recorded meadow fatigue (hand / blend / random-gate drivers, worlds 100-291), half synthetic lines with jumps'),
                consumer='decide/choose.py WindowLatch (LATCH=cell:<name>): writes the frozen ring bit bit_ring_b4_s2 -> held',
                scores=sc, ready=False, passes_bar=ready, bar=f'zone >= {BAR_ZONE} and latch agreement >= {BAR_LATCH} at 1x-3x, recorded (fresh worlds 9000+) and synthetic',
                note='not ready until a verification pool lead is verified by another agent (AGENTS.md)', minutes=round((time.time() - t0) / 60, 1))
    nm = 'window' + TAG
    lib.save(f'{nm}_avg_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/{nm}_s{SEED}.json', 'w'), indent=1)
    print(f'{nm}_avg_s{SEED}: passes bar {ready} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()
