"""The COMPARE school (log 2026-12-12, thread "Replace handwritten parts with trained ones"): one general shelf skill, "is a above b?".
Cell [F, P, F] on the field port: field slice 0 = (GIN x a, 0), field slice 2 = (GIN x b, 0); slice 1's arrow x = s = sign(a - b), one
tick late. The window cell (decide/latch_school.py) failed 0/9 to make a flat middle with two kinks; a comparator needs one kink, the shape
those cells drifted to (an odd S about their centre). Two copies of the same frozen comparator make the rest latch's set/reset writes:
  c = (s(level, .75) + s(level, .15)) / 2   (+1 above .75, -1 below .15, 0 between)  -> frozen ring bit bit_ring_b4_s2 -> held
The two arrows add in the bit's write field (two arrows written into one field slice: geometry). The thresholds .75 and .15 are wiring
constants, as the hand rule's were.
Averaged links, density 0.5-3x per batch after CURR steps at 1x (owner rule), jitter 0.05, port noise.
Inputs: a = level lines (slow drifts, plateaus, jumps), b = a threshold held for a while then moved (random in [0, 1]); a third of the
batches use b in {.15, .75} so the shelf part is also schooled where the latch uses it.
  GIN=4 SEED=1 python library/compare_school.py -> library/parts/compare_g<GIN>_avg_s<seed>.{pt,json}, library/results/compare_g<GIN>_s<seed>.json
Test at 0.5x, 1x, 2x, 3x (2 draws each):
  sign   share of ticks with |a - b| > .03 where s has the right sign and |s| >= .8 (random b, fresh lines)
  latch  the composed rest latch (two copies + frozen bit) against the hand latch on recorded fatigue (fresh meadows 9000-9063) and synthetic
         lines (as decide/latch_school.py: 3 ticks' grace; the bit with the hand comparators scores .981-.986), and vs_bit (same tick)
Bar (1x-3x): latch >= .97 on recorded and synthetic lines (the use); sign is reported."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'decide'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import density as DN, school as SC, port as PT, lib
DN.KEEP_HEAR = False
SEED, STEPS, CURR = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), int(os.environ.get('CURR', '300'))
GIN, TAG = float(os.environ.get('GIN', '4')), os.environ.get('TAG', '')
MS, MS_TEST = [float(x) for x in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')], [0.5, 1.0, 2.0, 3.0]
LAY, OUT, BAR_LATCH, MARGIN, LATCH_TH = ['F', 'P', 'F'], 1, 0.97, 0.03, (0.75, 0.15)
os.makedirs(f'{HERE}/results', exist_ok=True)


def lines(B, T, rng):
    """level lines [B, T]: slow drifts with random turns, plateaus, sudden jumps, clipped to [0, 1]"""
    X = np.zeros((B, T), np.float32)
    for i in range(B):
        f, df = rng.uniform(0, 1), rng.uniform(-0.02, 0.02)
        for t in range(T):
            r = rng.random()
            if r < 0.03: df = rng.uniform(-0.02, 0.02)
            elif r < 0.04: df = 0.0
            elif r < 0.05: f = rng.uniform(0, 1)
            f = float(np.clip(f + df, 0, 1)); X[i, t] = f
    return X


def thresholds(B, T, rng, fixed=None):
    X = np.zeros((B, T), np.float32)
    for i in range(B):
        b = rng.choice(fixed) if fixed else rng.uniform(0, 1)
        for t in range(T):
            if rng.random() < 0.01: b = rng.choice(fixed) if fixed else rng.uniform(0, 1)
            X[i, t] = b
    return X


def target(a, b):
    s = torch.sign(torch.as_tensor(a) - torch.as_tensor(b)); return torch.cat([s[:, :1], s[:, :-1]], 1)     # one tick late (the port lag)


class Comparator:
    """one copy of a frozen compare part on W lanes at density m: step(a, b) -> s [W] (answers last tick's a, b)"""
    def __init__(self, p, W, m=1.0, rng=None, gin=GIN):
        self.st = DN.DenseStrip([None if s == 'F' else p for s in LAY], m, True, rng if rng is not None else np.random.default_rng(0))
        self.h = self.st.zeros(W); self.gin = gin
    @torch.no_grad()
    def step(self, a, b, noise=0.0):
        a, b = torch.as_tensor(np.asarray(a), dtype=torch.float32), torch.as_tensor(np.asarray(b), dtype=torch.float32)
        z = torch.zeros_like(a); f = torch.stack([torch.stack([self.gin * a, z], 1), torch.stack([self.gin * b, z], 1)], 1)
        self.h, ar = self.st.step(self.h, f, noise); return ar[:, OUT, 0].numpy()


def run(p, a, b, m=1.0, rng=None, noise=0.0, gin=GIN):
    st = DN.DenseStrip([None if s == 'F' else p for s in LAY], m, True, rng if rng is not None else np.random.default_rng(0))
    a, b = torch.as_tensor(a, dtype=torch.float32), torch.as_tensor(b, dtype=torch.float32); z = torch.zeros_like(a)
    f = torch.stack([torch.stack([gin * a, z], -1), torch.stack([gin * b, z], -1)], 2); h = st.zeros(a.shape[0]); out = []
    for t in range(a.shape[1]):
        h, ar = st.step(h, f[:, t], noise); out.append(ar[:, OUT, 0])
    return torch.stack(out, 1)


@torch.no_grad()
def test(p, rec):
    import choose as CH, latch_school as LS
    rows = {}
    for m in MS_TEST:
        sg = []
        for dr in range(2):
            rng = np.random.default_rng(800 + 31 * dr + int(10 * m)); a, b = lines(128, 400, rng), thresholds(128, 400, rng)
            s = run(p, a, b, m, rng).numpy(); y = target(a, b).numpy(); d = np.concatenate([(a - b)[:, :1], (a - b)[:, :-1]], 1)
            k = np.abs(d) > MARGIN; k[:, :5] = False; sg.append(float(((np.sign(s) == y) & (np.abs(s) >= 0.8))[k].mean()))
        rows[f'm{m:g}_sign'] = round(float(np.mean(sg)), 4)
        for src in ('rec', 'syn'):
            ls, vb = [], []
            for dr in range(2):
                rng = np.random.default_rng(700 + 31 * dr + int(10 * m)); L = rec[:, :600] if src == 'rec' else LS.synth(128, 600, rng)
                r2 = np.random.default_rng(900 + dr + int(10 * m)); cl = latch_run(p, L, m, r2); hl = LS.hand_latch(L)
                agree = (cl[:, 10:] > 0.5) == (hl[:, 10:] > 0.5)
                for g in range(1, 4): agree |= (cl[:, 10:] > 0.5) == (hl[:, 10 - g:-g] > 0.5)
                ls.append(float(agree.mean()))
                bb = CH.BitLatch(L.shape[0], m, np.random.default_rng(900 + dr + int(10 * m))); bl = np.stack([bb.step(L[:, t]) for t in range(L.shape[1])], 1)
                vb.append(float(((cl[:, 10:] > 0.5) == (bl[:, 10:] > 0.5)).mean()))
            rows[f'm{m:g}_{src}'] = dict(latch=round(float(np.mean(ls)), 4), vs_bit=round(float(np.mean(vb)), 4))
    return rows


def latch_run(p, L, m, rng):
    """the composed rest latch on levels L [B, T] -> held [B, T], as decide/choose.py CompareLatch runs it"""
    import choose as CH
    lt = CH.CompareLatch(L.shape[0], m, rng, part=p, gin=GIN); return np.stack([lt.step(L[:, t]) for t in range(L.shape[1])], 1)


def main():
    t0 = time.time(); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 505)
    import select_school as SS
    net = SC.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, 1e-3); hist = []
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice(MS))
        a = lines(32, 100, rng); b = thresholds(32, 100, rng, list(LATCH_TH) if step % 3 == 0 else None)
        o = run(net.part(), a, b, m, rng, PT.NOISE); loss = ((o - target(a, b))[:, 3:] ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'compare g{GIN:g} s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); rec = SS.record(list(range(9000, 9064)), 'hand')[..., 1]; sc = test(p, rec); print(f'compare g{GIN:g} s{SEED} test {json.dumps(sc)}', flush=True)
    passes = all(v['latch'] >= BAR_LATCH for k, v in sc.items() if isinstance(v, dict) and not k.startswith('m0.5'))
    meta = dict(kind='cell', job='compare', seed=SEED, rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05 (300 steps at 1x first)',
                port=dict(slots=LAY, out_slices=[OUT], out_code='dip (x)', fields=['(GIN x a, 0)', '(GIN x b, 0)'], outputs=['s = sign(a - b), one tick late'], gain=GIN),
                scaffolds=dict(), uses=dict(rest_latch='decide/choose.py CompareLatch (LATCH=cmp:<name>): c = (s(fatigue, .75) + s(fatigue, .15)) / 2 -> ring bit bit_ring_b4_s2'),
                school=dict(script='library/compare_school.py', env=dict(SEED=SEED, STEPS=STEPS, TAG=TAG, MS=MS, CURR=CURR, GIN=GIN), teacher='sign(a - b), one tick late',
                            inputs='level lines with drifts, plateaus and jumps; thresholds random in [0, 1] (a third of batches .15 / .75)'),
                scores=sc, ready=False, passes_bar=passes, bar=f'composed rest latch agrees with the hand latch >= {BAR_LATCH} at 1x-3x, recorded (fresh worlds 9000+) and synthetic',
                note='not ready until a verification pool lead is verified by another agent (AGENTS.md)', minutes=round((time.time() - t0) / 60, 1))
    nm = f'compare_g{GIN:g}{TAG}'
    lib.save(f'{nm}_avg_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/{nm}_s{SEED}.json', 'w'), indent=1)
    print(f'{nm}_avg_s{SEED}: passes bar {passes} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()
