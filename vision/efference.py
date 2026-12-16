"""Efference copy: the forward and inverse pair for vision (vision/PLAN_flyvision.md, rungs 3-4; person 12-09 21:11: "causing needs a
two way route. You see what you cause and you use what you see to try to cause the same pattern").

The eye is the frozen shelf motion stack in a drum (vision/drum.py). Two new cells, both on the standard port (library/port.py: input in a
field slice, output = arrow x of the last part slice), both warm-started from the shelf relay (relay_avg_s3: a delay line), both schooled
with density-averaged links at a new density each batch (0.5, 0.75, 1, 2, 3x, jitter 0.05; library/density.py DenseStrip norm=True):

  FORWARD  F: own turn command u -> the flow the eye will report because of it ("if I do this, I will see that").
              School: motor babbling in a still drum; target = what the frozen eye actually reported.
              Use: residual r = f - F(u) is the flow the WORLD caused (reafference removed, von Holst & Mittelstaedt 1950).
  INVERSE  G: wanted self-caused flow s -> command u ("to see that, I should do this").
              School: through the frozen F only (distal teacher: F teaches G; no world needed): F(G(s)) should equal s, LAG ticks late.

  JOB=forward SEED=1 python -B vision/efference.py   -> runs/eff_fwd_s<seed>.pt, results/eff_fwd_s<seed>.json
  JOB=inverse SEED=1 FSEED=1 python -B vision/efference.py   -> runs/eff_inv_s<seed>.pt, results/eff_inv_s<seed>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import drum as DR, density as DN, school as SC, lib, port as PT
DN.KEEP_HEAR = False
JOB, SEED = os.environ.get('JOB', 'forward'), int(os.environ.get('SEED', '1')); FSEED = int(os.environ.get('FSEED', str(SEED)))
NP = int(os.environ.get('NP', '4')); STEPS = int(os.environ.get('STEPS', '1500')); LAG = int(os.environ.get('LAG', '6'))
MS = [0.5, 0.75, 1.0, 2.0, 3.0]; MS_TEST = [0.5, 1.0, 2.0, 3.0]; WARM = 12; T = 120; BATCH = 32; INIT = os.environ.get('INIT', 'relay_avg_s3')
LAY = ['F'] + ['P'] * NP; OUT = NP
UIN = 0.8                                   # the command enters the field slice as an arrow of length 0.8 u (the relay's range)
HALF = int(os.environ.get('HALF', '1'))     # the input join is a HALF TURN (port.turn 'half', a geometric operation): turning left slides the
                                            # world right, so the eye's number has the opposite sign of the command. HALF=0: straight join
                                            # (first run, log 2026-12-12 20:06: 3/3 seeds learned only the mean, the relay cannot flip a sign)
SUF = ('' if HALF else '_straight') + os.environ.get('ESUF', '')   # ESUF: weights for another eye (VEYE, drum.py)


class Cell(torch.nn.Module):
    """a shelf-format part (school.Part tensors), warm-started from a shelf part"""
    def __init__(self, seed, init=INIT):
        super().__init__(); self.p = SC.Part(seed)
        if init:
            q = lib.load(init); logit = lambda v: torch.log(v.clamp(1e-3, 1 - 1e-3) / (1 - v.clamp(1e-3, 1 - 1e-3)))
            with torch.no_grad():
                self.p.r_raw.copy_(logit(q['r'])); self.p.th.copy_(q['th']); self.p.z_raw.copy_(logit(q['z']))
                for k in ('B', 'G', 'A', 'base'): getattr(self.p, k).copy_(q[k])

    def part(self, detach=False): return self.p.part(detach)


def cell(p, x, m, rng, gain=UIN):
    """run the cell on x [B, T] (field slice 0 gets (gain x, 0)) at density m -> output [B, T]"""
    st = DN.DenseStrip([None if s == 'F' else p for s in LAY], m, True, rng); B, Tn = x.shape; h = st.zeros(B); out = []
    for t in range(Tn):
        fld = torch.stack([gain * x[:, t], torch.zeros(B)], 1)[:, None]
        h, ar = st.step(h, PT.turn(fld, 'half') if HALF else fld); out.append(ar[:, OUT, 0])
    return torch.stack(out, 1)


# ------------------------------------------------------------------ data from the frozen eye
def pool(n, rng, eye='s1', ms=(1.0, 2.0, 3.0), drift=0.0, kind='mixed'):
    """n babbling sequences in drums (eye density cycling through ms); drift > 0: the drum also turns (vmax drift) in 60% of them"""
    out = []
    for i, m in enumerate(ms):
        k = n // len(ms); u = DR.babble(k, T, rng); d = DR.drift(k, T, rng, drift) if drift else None
        out.append(DR.record(k, T, rng, eye, m, u=u, d=d, kind=kind))
    return {key: torch.tensor(np.concatenate([o[key] for o in out]), dtype=torch.float32) for key in out[0]}


def fir(u, f, L=16):
    """hand scaffold reference: the best linear filter from the last L commands to the eye number (least squares on the training pool)"""
    U = torch.stack([torch.cat([torch.zeros(u.shape[0], k), u[:, :u.shape[1] - k]], 1) for k in range(L)], -1)
    A = U[:, WARM:].reshape(-1, L); y = f[:, WARM:].reshape(-1); return torch.linalg.lstsq(A, y[:, None]).solution[:, 0]


def fir_run(w, u):
    L = len(w); U = torch.stack([torch.cat([torch.zeros(u.shape[0], k), u[:, :u.shape[1] - k]], 1) for k in range(L)], -1); return U @ w


def corr(a, b): a, b = a.flatten().numpy(), b.flatten().numpy(); return float(np.corrcoef(a, b)[0, 1])


def best_lag_corr(a, b, lags=range(0, 12)):
    """max over lag L of corr(a(t), b(t - L)) for a, b [B, T]"""
    c = {L: corr(a[:, WARM + L:], b[:, WARM:b.shape[1] - L]) for L in lags}; L = max(c, key=c.get); return c[L], L


# ------------------------------------------------------------------ forward school
def train_forward():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 301); t0 = time.time()
    data = pool(int(os.environ.get('POOL', '1536')), rng); print(f'pool {data["u"].shape} {time.time() - t0:.0f}s', flush=True)
    net = Cell(SEED); opt = torch.optim.Adam(net.parameters(), lr=float(os.environ.get('LR', '0.005'))); hist = []
    for step in range(1, STEPS + 1):
        idx = torch.tensor(rng.choice(len(data['u']), BATCH, replace=False)); m = float(rng.choice(MS))
        o = cell(net.part(), data['u'][idx], m, rng); loss = ((o[:, WARM:] - data['f'][idx, WARM:]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1: hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'fwd s{SEED} step {step} m {m} loss {loss.item():.5f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); torch.save(p, f'{HERE}/runs/eff_fwd{SUF}_s{SEED}.pt'); w = fir(data['u'], data['f'])
    return p, w, hist, time.time() - t0


@torch.no_grad()
def test_forward(p, w, seed=SEED):
    """fresh drums (new textures), never seen: (1) still drum, babbling: does F(u) match the eye? (2) drum turning too: is the residual
    the world's turn, with the own turn removed?"""
    ev = {}
    for eye in ('s1', 's5', 's7'):
        for em in ((1.0, 2.0, 3.0) if eye == 's1' else (2.0,)):
            rng = np.random.default_rng(7000 + 10 * int(em) + int(eye[1:])); still = pool(96, rng, eye, (em,)); ex = pool(96, rng, eye, (em,), drift=0.3)
            fx = fir_run(w, still['u'])[:, WARM:]; row = dict(fir_corr=corr(fx, still['f'][:, WARM:]))
            r_fir = ex['f'] - fir_run(w, ex['u'])
            row['raw_vs_world'], row['raw_lag'] = best_lag_corr(ex['f'], ex['d']); row['raw_vs_self'] = best_lag_corr(ex['f'], -ex['w'])[0]
            row['fir_vs_world'], _ = best_lag_corr(r_fir, ex['d']); row['fir_vs_self'] = best_lag_corr(r_fir, -ex['w'])[0]
            for cm in MS_TEST:
                crng = np.random.default_rng(9000 + int(10 * cm)); o = cell(p, still['u'], cm, crng)
                r = ex['f'] - cell(p, ex['u'], cm, crng)
                row[f'F_m{cm:g}_corr'] = corr(o[:, WARM:], still['f'][:, WARM:]); row[f'F_m{cm:g}_rmse'] = float(torch.sqrt(((o - still['f'])[:, WARM:] ** 2).mean()))
                row[f'F_m{cm:g}_res_vs_world'] = best_lag_corr(r, ex['d'])[0]; row[f'F_m{cm:g}_res_vs_self'] = best_lag_corr(r, -ex['w'])[0]
            ev[f'eye{eye}_m{em:g}'] = row; print(f'fwd s{seed} eye{eye} m{em:g}', {k: round(v, 3) for k, v in row.items()}, flush=True)
    return ev


# ------------------------------------------------------------------ inverse school (through the frozen forward cell only)
def wanted(B, Tn, rng, amp=0.45):
    """wanted self-caused flow: slow steps and ramps (cord.line), in eye units"""
    import cord
    return amp * cord.line(B, Tn, rng)


def train_inverse():
    pf = torch.load(f'{HERE}/runs/eff_fwd{SUF}_s{FSEED}.pt'); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 503); t0 = time.time()
    net = Cell(SEED + 40); opt = torch.optim.Adam(net.parameters(), lr=float(os.environ.get('LR', '0.005'))); hist = []
    for step in range(1, STEPS + 1):
        s = wanted(BATCH, T, rng); m = float(rng.choice(MS)); mf = float(rng.choice(MS))
        u = cell(net.part(), s, m, rng); u = torch.clamp(u / UIN, -1, 1)            # the cell's arrow x read as a command in [-1, 1]
        o = cell(pf, u, mf, rng); y = torch.cat([torch.zeros(BATCH, LAG), s[:, :T - LAG]], 1)
        loss = ((o[:, WARM + LAG:] - y[:, WARM + LAG:]) ** 2).mean() + 0.01 * (u ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1: hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'inv s{SEED} (F s{FSEED}) step {step} m {m} loss {loss.item():.5f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); torch.save(p, f'{HERE}/runs/eff_inv{SUF}_s{SEED}.pt'); return p, hist, time.time() - t0


def to_cmd(p, s, m, rng): return torch.clamp(cell(p, s, m, rng) / UIN, -1, 1)


@torch.no_grad()
def test_inverse(p, seed=SEED):
    """in the REAL drum (not through F): command u = G(s); does the eye then see s (LAG ticks late)? Also 'mimic': s is a flow pattern
    the eye recorded while the drum turned by itself, played back by the bug's own turning in a still drum."""
    ev = {}
    for eye in ('s1', 's5'):
        for em in ((1.0, 2.0, 3.0) if eye == 's1' else (2.0,)):
            rng = np.random.default_rng(8000 + 10 * int(em) + int(eye[1:])); s = wanted(64, T, rng)
            seen = DR.record(64, T, rng, eye, em, d=(0.5 * np.clip(wanted(64, T, rng).numpy() / 0.6, -1, 1)) * 0.6)   # a drum-driven pattern
            pat = torch.tensor(seen['f'])
            row = {}
            for cm in MS_TEST:
                crng = np.random.default_rng(9100 + int(10 * cm))
                for name, target in (('steps', s), ('mimic', pat)):
                    u = to_cmd(p, target, cm, crng).numpy(); got = torch.tensor(DR.record(64, T, rng, eye, em, u=u)['f'])
                    c, L = best_lag_corr(got, target); y = torch.cat([torch.zeros(64, LAG), target[:, :T - LAG]], 1)
                    row[f'G_m{cm:g}_{name}_corr'] = c; row[f'G_m{cm:g}_{name}_lag'] = L
                    row[f'G_m{cm:g}_{name}_rmse_at_LAG'] = float(torch.sqrt(((got - y)[:, WARM + LAG:] ** 2).mean()))
                    row[f'{name}_target_sd'] = float(target[:, WARM:].std())
            ev[f'eye{eye}_m{em:g}'] = row; print(f'inv s{seed} eye{eye} m{em:g}', {k: round(v, 3) for k, v in row.items()}, flush=True)
    return ev


def main():
    if JOB == 'forward':
        p, w, hist, sec = train_forward(); ev = test_forward(p, w)
        out = dict(job=JOB, seed=SEED, np=NP, steps=STEPS, init=INIT, hist=hist, test=ev, fir=w.tolist(), minutes=sec / 60)
        json.dump(out, open(f'{HERE}/results/eff_fwd{SUF}_s{SEED}.json', 'w'), indent=1)
    else:
        p, hist, sec = train_inverse(); ev = test_inverse(p)
        json.dump(dict(job=JOB, seed=SEED, fseed=FSEED, np=NP, lag=LAG, steps=STEPS, init=INIT, hist=hist, test=ev, minutes=sec / 60),
                  open(f'{HERE}/results/eff_inv{SUF}_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
