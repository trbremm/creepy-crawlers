"""Wave relay school: a relay chain that carries oscillating signals, not only held steps (log 2026-12-13, perpendicular channels).

Why: the shelf relays were schooled on bug/cord.py lines (steps and ramps held 8-60 ticks). Over 12 slices they smear a wave, so two
wants on quadrature carriers leak into each other (log 2026-12-13 02:35: shared pair passes for 1 relay seed of 3), and the field relays
carry no wave at all. Same port, same target (each slice = the slice before, one tick late), richer signal:
  1/3 of the batch: a cord line (so it stays a cord relay);
  2/3: two wants on quadrature carriers, g (a(t) cos(w t + p) + b(t) sin(w t + p)), period 8-32 ticks, a and b held 8-48 ticks then jump,
       g in 0.3-0.55 (peaks within the cord line's range), sometimes plus a slow line.
Project rules: density-averaged links (DenseStrip norm=True), each batch at a density drawn from 0.5, 0.75, 1, 2, 3 with jitter 0.05,
0-3 field joins per batch as the shelf school. Warm start from the shelf cord relay relay_avg_s<INIT> (the part it would replace).
  SEED=1 INIT=1 STEPS=2500 python library/wave_relay_school.py -> library/parts/wrelay_avg_s<seed>.{pt,json} (ready false: a lead)"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'bug'))
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import density as DN, school as SC, lib, port as PT
from cord import line
DN.KEEP_HEAR = False
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '2500'))
INIT = os.environ.get('INIT', str(SEED)); MS = [0.5, 0.75, 1.0, 2.0, 3.0]; NSEG = 12; LR = float(os.environ.get('LR', '0.003'))


def waves(B, T, rng):
    t = np.arange(T)[None].astype(np.float32); P = rng.uniform(8, 32, (B, 1)); ph = rng.uniform(0, 2 * np.pi, (B, 1)); w = 2 * np.pi * t / P + ph
    def held():
        out = np.zeros((B, T), np.float32)
        for b in range(B):
            k = 0
            while k < T: h = int(rng.integers(8, 49)); out[b, k:k + h] = rng.uniform(-1, 1); k += h
        return out
    g = rng.uniform(0.3, 0.55, (B, 1)); x = g * (held() * np.cos(w) + held() * np.sin(w))
    slow = line(B, T, rng).numpy() * 0.3 * (rng.random((B, 1)) < 0.3)
    return torch.tensor(np.clip(x + slow, -1, 1), dtype=torch.float32)


def signal(B, T, rng):
    x = waves(B, T, rng); keep = torch.tensor(rng.random(B) < 1 / 3)
    return torch.where(keep[:, None], line(B, T, rng), x)


class Init(torch.nn.Module):
    """the shelf part's tensors as trainable parameters (r, z through logits as SC.Part)"""
    def __init__(self, p):
        super().__init__(); lg = lambda v: torch.log(v.clamp(1e-3, 1 - 1e-3) / (1 - v.clamp(1e-3, 1 - 1e-3)))
        self.r_raw = torch.nn.Parameter(lg(p['r'].clone())); self.th = torch.nn.Parameter(p['th'].clone()); self.z_raw = torch.nn.Parameter(lg(p['z'].clone()))
        self.B = torch.nn.Parameter(p['B'].clone()); self.G = torch.nn.Parameter(p['G'].clone()); self.A = torch.nn.Parameter(p['A'].clone().reshape(())); self.base = torch.nn.Parameter(p['base'].clone())
    part = SC.Part.part


def run(p, kinds, x, m, rng, noise=0.0):
    st = DN.DenseStrip([None if k == 'F' else p for k in kinds], m, True, rng); B, T = x.shape; h = torch.zeros(B, st.N)
    prev = torch.zeros(B, len(kinds), 2); out = []; joins = [i for i in st.fidx if i > 0]
    for t in range(T):
        f = torch.stack([torch.stack([x[:, t], torch.zeros(B)], 1)] + [prev[:, i - 1] for i in joins], 1)
        h, prev = st.step(h, f)
        if noise: h = h + noise * torch.randn_like(h)
        out.append(prev[..., 0])
    return torch.stack(out, 1)


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 4242)
    net = Init(lib.load(f'relay_avg_s{INIT}')) if INIT != 'none' else SC.Part(SEED)
    opt = torch.optim.Adam(net.parameters(), lr=LR); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        k = int(rng.integers(0, 4)); cuts = sorted(rng.choice(np.arange(1, NSEG), k, replace=False).tolist()) if k else []
        kinds = SC.chain_kinds(np.diff([0] + cuts + [NSEG]).tolist()); T = len(kinds) + SC.WARM + 64; x = signal(24, T, rng)
        m = float(rng.choice(MS)); Y, mk = SC.chain_design(x, kinds); out = run(net.part(), kinds, x, m, rng, PT.NOISE)
        di = [i for i, kk in enumerate(kinds) if kk == 'P']; loss = (((out - Y) ** 2) * mk[None])[:, :, di].sum() / (mk[:, di].sum() * 24)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'wrelay s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); rows = []
    with torch.no_grad():
        for mm in [0.5, 1.0, 2.0, 3.0]:
            DN.JIT1 = 1; r = DN.relay(p, 12, mm, True, np.random.default_rng(500 + int(10 * mm)))
            rows.append(dict(m=mm, cord_line_n12=r)); print(json.dumps(rows[-1]), flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True)
    json.dump(dict(seed=SEED, init=INIT, steps=STEPS, hist=hist, rows=rows, secs=round(time.time() - t0)), open(f'{HERE}/results/wave_relay_s{SEED}.json', 'w'), indent=1)
    lib.save(f'wrelay_avg_s{SEED}', p, dict(kind='chain', job='relay', seed=SEED, port=lib.CHAIN_PORT, ready=False, made_of='volume',
             runtime='library/density.py DenseStrip (norm=True)', lead='perpendicular channels (log 2026-12-13)',
             school=dict(script='library/wave_relay_school.py', env=dict(SEED=SEED, INIT=INIT), steps=STEPS, slices=12, init=f'relay_avg_s{INIT}',
                         signal='1/3 cord line, 2/3 two held wants on quadrature carriers of period 8-32 ticks; density 0.5-3 + jitter 0.05 per batch; 0-3 joins'),
             scores={f"m{r['m']}": r['cord_line_n12'] for r in rows}))


if __name__ == '__main__':
    main()
