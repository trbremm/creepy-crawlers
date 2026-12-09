"""Two-way relay school: a chain part that shifts its contents ONE slice per tick, either way (log 2026-12-09, decision volume step 6).

Why: an up/down integrator by shape is a thermometer code in a chain (decide/integrator.py): UP shifts a FULL arrow in at the head, DOWN
shifts an EMPTY one in at the tail. The shelf relay shifts only one way. Its mirror image (the same points, the links' direction term
flipped: G -> -G, which is exactly the strip seen end for end) does carry backwards, but sags (bench: level RMSE 0.11-0.24 of full range):
the relay's points sit in the upstream third of each slice (z 0.1-0.4), so its mirror is a different part. A symmetrised point set (z and
1 - z) makes the two ways exact mirrors but copies badly. So this school teaches one part both ways at once:

  FWD tick: the strip steps with the part as it is;      head field writes the new value, tail field copies the last slice (open end)
  BWD tick: the strip steps with the part's G negated;   tail field writes the new value, head field copies the first slice
  target:   an exact shift register (one slice per tick), the state h shared by both ways

Warm start from the shelf relay (relay_avg_s3). Averaged links, density 0.5-3x with jitter 0.05 after a 1x curriculum (the project rule).
Half the batch is thermometer strings (+-0.8 runs: the counter), half random values in -0.8..0.8 (a general two-way tape).
  SEED=1 STEPS=3000 CURR=800 python library/twoway.py  -> library/parts/twoway_s<seed>.{pt,json}, library/results/twoway_s<seed>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in (os.path.join(HERE, '..', 'bug'),):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import density as DN, school as SC, lib, port as PT
DN.KEEP_HEAR = False
SEED, STEPS, CURR = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), int(os.environ.get('CURR', '800'))
NS, T, BATCH, LR = int(os.environ.get('NS', '12')), int(os.environ.get('T', '40')), 32, float(os.environ.get('LR', '0.003'))
MS = [0.5, 0.75, 1.0, 2.0, 3.0]; FULL = 0.8; INIT = os.environ.get('INIT', 'relay_avg_s3')


def flip(p): q = dict(p); q['G'] = -p['G']; return q


class Tape:
    """the two-way chain: NS part slices between a head and a tail field slice, B copies; the same points both ways"""
    def __init__(self, p, ns, m, seed, B, norm=True):
        slots = lambda q: [None] + [q] * ns + [None]
        if m == 1 and not DN.JIT1:
            self.fw, self.bw = PT.Strip(slots(p)), PT.Strip(slots(flip(p)))
        else:
            self.fw = DN.DenseStrip(slots(p), m, norm, np.random.default_rng(seed)); self.bw = DN.DenseStrip(slots(flip(p)), m, norm, np.random.default_rng(seed))
        self.S, self.ns, self.B = ns + 2, ns, B; self.h = self.fw.zeros(B); self.ar = torch.zeros(B, self.S, 2)

    def _pre(self, st, F):
        isf = st.fpt if hasattr(st, 'fpt') else st.isf
        return torch.where(isf[None], torch.einsum('bfc,nfc->bn', F, st.fw), self.h)

    def step(self, up, val, noise=0.0):
        """up [B] bool (True: forward tick, False: backward tick), val [B] the value shifted in -> arrows x of the part slices [B, ns]"""
        z = torch.zeros(self.B); v = torch.stack([val, z], 1)
        Ff, Fb = torch.stack([v, self.ar[:, self.S - 2]], 1), torch.stack([self.ar[:, 1], v], 1)
        hf, af = self.fw.step(self._pre(self.fw, Ff), Ff, noise)          # fields are written BEFORE the step, so the first slice hears
        hb, ab = self.bw.step(self._pre(self.bw, Fb), Fb, noise)          # this tick's value (one tick = one shift, no extra lag)
        u = up[:, None]; self.h = torch.where(u, hf, hb); self.ar = torch.where(u[:, :, None], af, ab)
        return self.ar[:, 1:self.S - 1]


def strings(B, T, rng, thermo):
    """ops [T, B] (True = forward) in runs, values [T, B]: thermometer (+0.8 in at the head, -0.8 in at the tail) or random"""
    ops = np.zeros((T, B), bool); cur = rng.random(B) < 0.5
    for t in range(T):
        sw = rng.random(B) < 0.3; cur = np.where(sw, ~cur, cur); ops[t] = cur
    vals = rng.uniform(-FULL, FULL, (T, B)); vals = np.where(thermo[None], np.where(ops, FULL, -FULL), vals)
    return torch.tensor(ops), torch.tensor(vals, dtype=torch.float32)


def targets(ops, vals, ns):
    B = ops.shape[1]; R = torch.zeros(B, ns); out = []
    for t in range(ops.shape[0]):
        R = torch.where(ops[t][:, None], torch.cat([vals[t][:, None], R[:, :-1]], 1), torch.cat([R[:, 1:], vals[t][:, None]], 1)); out.append(R)
    return torch.stack(out)


def run(p, ops, vals, ns, m, seed, noise=0.0):
    tp = Tape(p, ns, m, seed, ops.shape[1]); out = []; ys = []
    for t in range(ops.shape[0]):
        out.append(tp.step(ops[t], vals[t], noise)[..., 0]); ys.append(tp.ar[:, 1:tp.S - 1, 1])
    return torch.stack(out), torch.stack(ys)


@torch.no_grad()
def score(p, ns, m, seed, T=200, B=32):
    """thermometer counter (clamped random walk of the count) and a random tape: RMSE vs the exact register, level RMSE (full range 1)"""
    rng = np.random.default_rng(5000 + seed); res = {}
    # counter: a clamped walk, read as the mean arrow (0..1)
    tp = Tape(p, ns, m, seed, B); n = np.zeros(B); e = []
    for _ in range(ns + 2): tp.step(torch.zeros(B, dtype=torch.bool), torch.full((B,), -FULL))      # empty it first
    for t in range(T):
        r = rng.random(B); up = np.where(n >= ns, False, np.where(n <= 0, True, r < 0.5))
        tp.step(torch.tensor(up), torch.tensor(np.where(up, FULL, -FULL), dtype=torch.float32)); n += np.where(up, 1, -1)
        lev = ((tp.ar[:, 1:tp.S - 1, 0].mean(1) + FULL) / (2 * FULL)).clamp(0, 1).numpy(); e.append(lev - n / ns)
    e = np.array(e); res['level_rmse'] = float(np.sqrt((e ** 2).mean())); res['level_worst'] = float(np.abs(e).max())
    ops, vals = strings(B, T, rng, np.zeros(B, bool)); out, _ = run(p, ops, vals, ns, m, seed); R = targets(ops, vals, ns)
    res['tape_rmse'] = float(((out - R) ** 2).mean().sqrt()); res['tape_rmse_last50'] = float(((out[-50:] - R[-50:]) ** 2).mean().sqrt())
    return res


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED); net = SC.Part(SEED)
    if INIT != 'none':
        q = lib.load(INIT)
        with torch.no_grad():
            lg = lambda x: torch.log(x.clamp(1e-3, 1 - 1e-3) / (1 - x.clamp(1e-3, 1 - 1e-3)))
            net.r_raw.copy_(lg(q['r'])); net.z_raw.copy_(lg(q['z'])); net.th.copy_(q['th']); net.B.copy_(q['B']); net.G.copy_(q['G']); net.A.copy_(q['A'].reshape(())); net.base.copy_(q['base'])
    opt = torch.optim.Adam(net.parameters(), lr=LR); hist = []; t0 = time.time(); best = (1e9, None)
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= CURR else float(rng.choice(MS)); ops, vals = strings(BATCH, T, rng, rng.random(BATCH) < 0.5)
        out, ys = run(net.part(), ops, vals, NS, m, int(rng.integers(1 << 30)), PT.NOISE); R = targets(ops, vals, NS)
        loss = ((out - R) ** 2).mean() + 0.25 * (ys ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f's{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); rows = []
    for ns in (12, 16, 24):
        for m in (0.5, 1.0, 2.0, 3.0):
            for dr in range(1 if m == 1 else 2):
                r = dict(ns=ns, m=m, draw=dr, **score(p, ns, m, 100 * dr + int(10 * m) + ns)); rows.append(r); print(json.dumps(r), flush=True)
    base = [dict(ns=16, m=m, ref=INIT, **score(lib.load(INIT), 16, m, int(10 * m) + 16)) for m in (0.5, 1.0, 2.0, 3.0)]
    for r in base: print('ref', json.dumps(r), flush=True)
    lv = [r['level_rmse'] for r in rows if r['ns'] == 16]; ok = max(lv) < 0.05
    res = dict(seed=SEED, steps=STEPS, curr=CURR, lr=LR, ns=NS, init=INIT, hist=hist, rows=rows, ref=base, secs=round(time.time() - t0), ready=ok)
    os.makedirs(f'{HERE}/results', exist_ok=True); json.dump(res, open(f'{HERE}/results/twoway_s{SEED}{os.environ.get("TAG", "")}.json', 'w'), indent=1)
    lib.save(f'twoway_s{SEED}{os.environ.get("TAG", "")}', p, dict(kind='chain', job='twoway', seed=SEED, ready=ok,
             port=dict(layout='chain: [field] [part] x n [field]', reads='forward tick: the slice before (head field at the head); backward tick (G negated): the slice after (tail field at the tail)',
                       writes='own arrow x', lag=1, ops='forward = the part; backward = the same points with G -> -G (end-for-end mirror); not stepped between ticks: holds'),
             runtime='library/twoway.py Tape (DenseStrip, averaged links, any density)', bar='counter level RMSE < 0.05 at 16 slices, density 0.5-3x',
             school=dict(script='library/twoway.py', env=dict(SEED=SEED, STEPS=STEPS, CURR=CURR, LR=LR, NS=NS, INIT=INIT), steps=STEPS, slices=NS,
                         signal='shift-register strings in runs (switch p .3): half thermometer +-0.8, half random values; density 1x for CURR steps then 0.5-3x'),
             scores={f"n{r['ns']}_m{r['m']}_d{r['draw']}": dict(level=round(r['level_rmse'], 4), tape=round(r['tape_rmse'], 4)) for r in rows},
             log='LOG 2026-12-09 (decision volume: integrator)'))


if __name__ == '__main__':
    main()
