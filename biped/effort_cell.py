"""Effort cell school (log 2026-12-09 effort): the slow body-layer memory of how hard the walk has been, as a trained FIELD part.

Skill: a unit-gain low-pass of its input, y <- clip(LAM y + (1 - LAM) u, -.5, .5), read one tick late (the port lag).
Layout [F(u, 0), P, P]; output = arrow x of slice 1. Bar: RMSE to the late teacher < .05 (arrow units; range +-.5) at 1/2x-3x density.
School: inputs are piecewise-constant levels in -.5..+.5 (held 5-60 ticks, a fifth of them 0) plus a gait-like ripple (sine, period 6-14
ticks, amplitude 0-.15) and noise .03, like the shortfall a walker feels step by step. FieldPart (library/fieldpart.py), averaged links,
density drawn from MS each batch after 300 ticks at 1x, jitter .05. Rest state: every run starts from the zero state, and the test also
starts from random states (worst start: it must forget them and follow the input).
  SEED=1 [LAM=0.94 STEPS=3000] python biped/effort_cell.py          -> library/parts/effort_lp<lam>_s<seed>.{pt,json}
  python biped/effort_cell.py test <part> ...                         -> scores at 1/4x..3x
Runtime for the board: PartEffort (the hand law of biped/effort.py with its low-pass replaced by the cell, at density m), and LoopEffort
(the control with no training: a shelf arrow adder in a loop, a = LAM y, b = (1 - LAM) u)."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, HERE)
for p in (os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug'), os.path.join(ROOT, 'fly')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import port as PT, fieldpart as FP, lib
import effort as EF

LAM = float(os.environ.get('LAM', '0.94')); MS = [float(v) for v in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')]
MS_TEST = [0.25, 0.5, 0.75, 1.0, 2.0, 3.0]; LAY, OUT = ['F', 'P', 'P'], 1


def inputs(B, T, rng):
    u = np.zeros((B, T))
    for b in range(B):
        t = 0
        while t < T:
            h = int(rng.integers(5, 61)); v = 0.0 if rng.random() < 0.2 else rng.uniform(-0.5, 0.5); u[b, t:t + h] = v; t += h
        per, amp, ph = rng.uniform(6, 14), rng.uniform(0, 0.15), rng.uniform(0, 2 * math.pi)
        u[b] += amp * np.sin(2 * math.pi * np.arange(T) / per + ph) + 0.03 * rng.standard_normal(T)
    return torch.tensor(np.clip(u, -0.6, 0.6), dtype=torch.float32)


def teacher(u, lam=LAM, y0=None):
    y = torch.zeros(u.shape[0]) if y0 is None else y0.clone(); out = []
    for t in range(u.shape[1]):
        y = torch.clamp(lam * y + (1 - lam) * u[:, t], -0.5, 0.5); out.append(y)
    Y = torch.stack(out, 1); return torch.cat([Y[:, :1] * 0, Y[:, :-1]], 1)          # one tick late (the port lag)


def run(p, u, m, rng, noise=0.0, h0=None):
    FP.use(m, rng); st = PT.Strip([None if s == 'F' else p for s in LAY]); h = st.zeros(u.shape[0]) if h0 is None else h0(st); out = []
    f = torch.zeros(u.shape[0], 1, 2)
    for t in range(u.shape[1]):
        f = torch.stack([u[:, t], torch.zeros_like(u[:, t])], -1)[:, None]; h, ar = st.step(h, f, noise); out.append(ar[:, OUT, 0])
    FP.plain(); return torch.stack(out, 1)


@torch.no_grad()
def test(p, draws=3, T=400):
    rows = {}
    for m in MS_TEST:
        acc = []
        for dr in range(draws):
            rng = np.random.default_rng(8000 + 100 * dr + int(10 * m)); u = inputs(64, T, rng); y = teacher(u)
            o = run(p, u, m, rng); r0 = float(torch.sqrt(((o - y)[:, 5:] ** 2).mean()))
            # worst start: random states; judged after 60 ticks (about 4 time constants)
            o2 = run(p, u, m, rng, h0=lambda st: 0.8 * (2 * torch.rand(u.shape[0], st.N) - 1)); r1 = float(torch.sqrt(((o2 - y)[:, 60:] ** 2).mean()))
            # step response: time to reach 63% of a .4 step
            us = torch.zeros(1, 120); us[:, 10:] = 0.4; os_ = run(p, us, m, rng)[0].numpy(); ys = teacher(us)[0].numpy()
            k = int(np.argmax(os_[10:] > 0.63 * 0.4)) if (os_[10:] > 0.63 * 0.4).any() else 999
            acc.append(dict(rmse=r0, rmse_worst_start=r1, tau=k, final=float(os_[-1])))
        rows[f'm{m:g}'] = {k: round(float(np.mean([a[k] for a in acc])), 4) for k in acc[0]}
    return rows


def school(seed, steps):
    torch.manual_seed(seed); rng = np.random.default_rng(seed + 303); net = FP.FieldPart(seed)
    opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps, 1e-3); hist = []; t0 = time.time()
    for step in range(1, steps + 1):
        m = 1.0 if step <= 300 else float(rng.choice(MS)); T = int(rng.integers(80, 161))
        u = inputs(32, T, rng); y = teacher(u)
        if step > 300 and rng.random() < 0.3:      # some batches start from random states (forget them)
            o = run(net, u, m, rng, PT.NOISE, h0=lambda st: 0.8 * (2 * torch.rand(32, st.N) - 1)); w0 = 40
        else: o = run(net, u, m, rng, PT.NOISE); w0 = 3
        loss = ((o - y)[:, w0:] ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 6))); print(f'effort cell s{seed} step {step} m {m} rmse {loss.item() ** .5:.4f} {time.time() - t0:.0f}s', flush=True)
    return net, hist, time.time() - t0


def name_of(seed): return f'effort_lp{int(round(LAM * 100))}_s{seed}{os.environ.get("TAG", "")}'


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        for nm in sys.argv[2:]: print(nm, json.dumps(test(FP.load(nm))), flush=True)
        return
    seed = int(os.environ.get('SEED', '1')); steps = int(os.environ.get('STEPS', '3000'))
    net, hist, secs = school(seed, steps); net.requires_grad_(False); sc = test(net); print('test', json.dumps(sc), flush=True)
    ok = all(sc[f'm{m:g}']['rmse'] < 0.05 for m in (0.5, 1, 2, 3))
    nm = name_of(seed)
    FP.save(nm, net, dict(kind='cell', job='effort low-pass', seed=seed, field=True, sheets=net.L, H=net.H, ready=bool(ok), lam=LAM,
            port=dict(slots=LAY, out_slices=[OUT], out_code='arrow x = y, the low-pass of field arrow x'),
            school=dict(script='biped/effort_cell.py', env=dict(SEED=seed, LAM=LAM, MS=MS), steps=steps,
                        teacher='y <- clip(LAM y + (1-LAM) u, +-.5), one tick late; u piecewise levels + gait ripple + noise; 30% random starts'),
            scores=sc, bar='rmse < .05 at 1/2x-3x', minutes=round(secs / 60, 1), log='log/2026-12-09 effort'))
    os.makedirs(f'{HERE}/results', exist_ok=True); json.dump(dict(hist=hist, scores=sc), open(f'{HERE}/results/{nm}.json', 'w'), indent=1); print('saved', nm, 'ready', ok, flush=True)


# ------------------------------------------------------------------ runtimes for the board
class PartEffort(EF.HandEffort):
    """the hand law with its low-pass replaced by the trained cell, run at density m (a fresh cloud per walker)"""
    def __init__(self, g=None, part=None, m=1.0, rng=None):
        super().__init__(g); p = FP.load(part or os.environ.get('EPART', 'effort_lp94_s1')); FP.use(m, rng or np.random.default_rng(0))
        self.st = PT.Strip([None if s == 'F' else p for s in LAY]); FP.plain(); self.h = self.st.zeros(1); self.scale = 1.0
        if os.environ.get('ECAL', 'none') == 'probe':          # calibration probe, no retraining: hold u = +-.5 on a copy of this very cloud and
            with torch.no_grad():                                # scale so the top reads .5 (the cell compresses its top to ~.4; log 2026-12-09 effort)
                top = []
                for u in (0.5, -0.5):
                    h = self.st.zeros(1)
                    for _ in range(150): h, ar = self.st.step(h, torch.tensor([[[u, 0.0]]], dtype=torch.float32))
                    top.append(abs(float(ar[0, OUT, 0])))
            self.scale = 0.5 / max(0.2, float(np.mean(top)))
    @torch.no_grad()
    def low(self, u):
        self.h, ar = self.st.step(self.h, torch.tensor([[[u, 0.0]]], dtype=torch.float32)); self.y = float(ar[0, OUT, 0]); return self.scale * self.y


class LoopEffort(EF.HandEffort):
    """control with no training: one shelf arrow adder fed its own output (a = LAM y) and the input (b = (1 - LAM) u): an integrator by loop"""
    def __init__(self, g=None, part=None, m=1.0, rng=None):
        super().__init__(g); import board as BD
        self.A = BD.make_adders('part', 1, int(os.environ.get('LOOPSEED', '1')), m, rng or np.random.default_rng(0))
    def low(self, u):
        L = self.g['LAM']; o = self.A.step(np.array([[L * self.y, 0.0]]), np.array([[(1 - L) * u, 0.0]])); self.y = float(np.clip(o[0, 0], -.5, .5)); return self.y


if __name__ == '__main__':
    main()
