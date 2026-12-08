"""Bend cord school (2026-12-09, LOG 2026-12-09 00:13): the relay that carries a bend down a walking body (library/bendsteer.py).

The shelf relay passes a slow steer line on 12 slices (values held 8-60 ticks). The bend cord is the same chain clocked by distance,
so it must HOLD values for hundreds of ticks over 50-120 slices (pieces of 4 joined by field slices, 5 relay ticks per body joint).
The averaged shelf relays drift there (hold test mean error 0.16-0.23, overshoot). This school stands on them: it starts from an averaged
relay part (relay_avg_s<FROM>) and fine-tunes it on long holds, averaged links at mixed density (AVG rule, school.py), joins every 4.
  FROM=2 SEED=1 STEPS=1500 python library/bendcord_school.py   -> library/parts/bendcord_avg_f<FROM>_s<SEED>.{pt,json}
Bar: one piece (4 slices behind a field slice, as library/bendsteer.py JointCords uses it) holds 21 levels in [-1, 1]: mean |error| < 0.015, worst < 0.04 at 1x;
at 0.5x, 2x, 3x density with jitter 0.05 too."""
import os, sys, json, time, math
os.environ['JOB'] = 'relay'; os.environ['AVG'] = '1'
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import school as SC, lib, port as PT, density as DN
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
FROM, SEED, STEPS = int(os.environ.get('FROM', '2')), int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '1500'))
PIECE, MSUB = 4, 5


STEADY_W, SETTLE = float(os.environ.get('STEADY_W', '0.1')), int(os.environ.get('SETTLE', '12'))


def steady(Y):
    """1 where Y [B, T, S] has not changed over the last SETTLE ticks"""
    d = (Y[:, 1:] - Y[:, :-1]).abs() > 1e-6; d = torch.cat([torch.ones_like(d[:, :1]), d], 1).float()
    k = torch.nn.functional.max_pool1d(d.permute(0, 2, 1), SETTLE, 1, padding=0)
    k = torch.cat([torch.ones(k.shape[0], k.shape[1], SETTLE - 1), k], 2).permute(0, 2, 1)
    return 1 - k


def hold_line(B, T, rng):
    """values held 20-200 ticks (uniform in [-1, 1], or 0, or +-0.9), moved over 0-15 ticks"""
    out = np.zeros((B, T), np.float32)
    for b in range(B):
        t, v = 0, rng.uniform(-1, 1)
        while t < T:
            hold = int(rng.integers(20, 201)); out[b, t:t + hold] = v; t += hold
            nv = float(rng.choice([rng.uniform(-1, 1), 0.0, rng.choice([-0.9, 0.9])])); ramp = int(rng.integers(0, 16))
            if ramp and t < T: seg = np.linspace(v, nv, ramp + 2)[1:-1]; n = min(ramp, T - t); out[b, t:t + n] = seg[:n]; t += ramp
            v = nv
    return torch.tensor(out)


class Net(torch.nn.Module):
    """a Part initialised from a shelf part's numbers"""
    def __init__(self, p):
        super().__init__(); lg = lambda x: torch.log(x.clamp(1e-4, 1 - 1e-4) / (1 - x.clamp(1e-4, 1 - 1e-4)))
        self.r_raw = torch.nn.Parameter(lg(p['r'].clone())); self.th = torch.nn.Parameter(p['th'].clone()); self.z_raw = torch.nn.Parameter(lg(p['z'].clone()))
        self.B = torch.nn.Parameter(p['B'].clone()); self.G = torch.nn.Parameter(p['G'].clone()); self.A = torch.nn.Parameter(p['A'].clone().reshape(())); self.base = torch.nn.Parameter(p['base'].clone())
    part = SC.Part.part


@torch.no_grad()
def hold_test(p, nj, m=1.0, rng=None, levels=(0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9, 0), hold=150):
    """the bend cord as bendsteer.FollowCord uses it: pieces of 4, joint k reads the slot with lag 5k; mean and worst |error| at the joints
    over the last third of each hold. m != 1: the strip at density m (jitter 0.05), averaged links."""
    n = int(math.ceil(((nj - 1) * MSUB + 2) / (PIECE + 1))) * PIECE + PIECE; kinds = SC.chain_kinds([PIECE] * (n // PIECE))
    x = torch.tensor(np.repeat(np.array(levels, np.float32), hold))[None]
    slots = [None if k == 'F' else p for k in kinds]
    st = PT.Strip.__wrapped__(slots) if hasattr(PT.Strip, '__wrapped__') else (SC._PlainStrip(slots) if m == 1.0 else DN.DenseStrip(slots, m, True, rng))
    B, T = x.shape; h = st.zeros(B); prev = torch.zeros(B, len(kinds), 2); out = []; joins = [i for i in st.fidx if i > 0]
    for t in range(T):
        f = torch.stack([torch.stack([x[:, t], torch.zeros(B)], 1)] + [prev[:, i - 1] for i in joins], 1); h, prev = st.step(h, f); out.append(prev[0, :, 0])
    out = torch.stack(out).numpy(); Y, _ = SC.chain_design(x, kinds); Y = Y[0].numpy()
    lag = np.full(len(kinds), 10 ** 9)                                        # designed lag of each slot = its index (1 tick per slice, joins included)
    want = np.arange(1, nj) * MSUB; pick = [int(w) for w in want]               # slot index = lag
    errs = []
    for li in range(len(levels)):
        a, b = li * hold + int(hold * 2 / 3), (li + 1) * hold
        errs.append(np.abs(out[a:b][:, pick] - levels[li]).max(0))
    E = np.array(errs); return dict(mean=float(E.mean()), worst=float(E.max()))


@torch.no_grad()
def piece_test(p, m=1.0, rng=None, hold=60):
    """one piece [F P P P P] as bendsteer.JointCords uses it: input held at 21 levels in [-1, 1]; |error| of the last slice at the end of each hold"""
    slots = [None] + [p] * PIECE; st = SC._PlainStrip(slots) if m == 1.0 else DN.DenseStrip(slots, m, True, rng); h = st.zeros(1); e = []
    for v in np.linspace(-1, 1, 21):
        for t in range(hold): h, ar = st.step(h, torch.tensor([[[float(v), 0.0]]]))
        e.append(float(ar[0, PIECE, 0]) - v)
    e = np.abs(np.array(e)); return dict(mean=float(e.mean()), worst=float(e.max()))


def main():
    t0 = time.time(); src = f'relay_avg_s{FROM}'; net = Net(lib.load(src)); torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 500)
    opt = torch.optim.Adam(net.parameters(), lr=float(os.environ.get('LR', '0.003'))); hist = []
    def report(tag):
        p = net.part(True); r = dict(piece=piece_test(p), n12=hold_test(p, 12))
        print(f'bendcord f{FROM} s{SEED} {tag}: piece mean {r["piece"]["mean"]:.3f} worst {r["piece"]["worst"]:.3f} | chain 12 mean {r["n12"]["mean"]:.3f} worst {r["n12"]["worst"]:.3f}  {time.time() - t0:.0f}s', flush=True)
        return r
    hist.append(dict(step=0, **report('start')))
    for step in range(1, STEPS + 1):
        nsl = int(rng.choice([4, 4, 8])); pieces = [PIECE] * (nsl // PIECE)
        kinds = SC.chain_kinds(pieces); T = len(kinds) + SC.WARM + int(rng.integers(100, 200)); x = hold_line(32, T, rng)
        Y, msk = SC.chain_design(x, kinds); out = SC.chain_run(net.part(), kinds, x, PT.NOISE); di = [i for i, kk in enumerate(kinds) if kk == 'P']
        w = msk[None] * (STEADY_W + (1 - STEADY_W) * steady(Y))                  # mostly scored where the slice's target has been still for SETTLE ticks
        loss = (((out - Y) ** 2) * w)[:, :, di].sum() / (w[:, :, di].sum())
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1: print(f'bendcord f{FROM} s{SEED} step {step} slices {nsl} loss {loss.item():.5f} {time.time() - t0:.0f}s', flush=True)
        if step % 500 == 0: hist.append(dict(step=step, loss=loss.item(), **report(f'step {step}')))
    p = net.part(True); sc = {}
    for m in (0.5, 1.0, 2.0, 3.0):
        sc[f'piece_x{m:g}'] = piece_test(p, m, np.random.default_rng(int(100 * m)))
        for nj in (12, 24):
            sc[f'hold_{nj}_x{m:g}'] = hold_test(p, nj, m, np.random.default_rng(int(100 * m) + nj))
    for k, v in sc.items(): print(f'bendcord f{FROM} s{SEED} {k}: mean {v["mean"]:.3f} worst {v["worst"]:.3f}', flush=True)
    sc['alone_12'] = SC.relay_score(p, [12], np.random.default_rng(912)); sc['joins_every4_24'] = SC.relay_score(p, [4] * 6, np.random.default_rng(974))
    print(f'bendcord f{FROM} s{SEED} relay tests: {sc["alone_12"]} {sc["joins_every4_24"]}', flush=True)
    ready = sc['piece_x1']['mean'] < 0.015 and sc['piece_x1']['worst'] < 0.04
    meta = dict(kind='chain', job='bendcord', seed=SEED, port=lib.CHAIN_PORT, ready=ready, from_part=src,
                school=dict(script='library/bendcord_school.py', env=dict(FROM=FROM, SEED=SEED, STEPS=STEPS), steps=STEPS, slices='4 or 8 (one or two pieces), joins every 4', loss='steady ticks weighted 1, moving 0.1 (STEADY_W)',
                            signal='values held 20-200 ticks, ramps 0-15', start=src),
                rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05', scores=sc, hist=hist,
                bar='piece test (one piece of 4 slices behind a field slice, input held 60 ticks at 21 levels in [-1, 1]) at 1x: mean |error| < 0.015, worst < 0.04 (the shelf relay s1, summed, has 0.013 / 0.025)',
                log='LOG 2026-12-09 00:13', minutes=round((time.time() - t0) / 60, 1))
    nm = f'bendcord_avg_f{FROM}_s{SEED}'; lib.save(nm, p, meta); print(f'{nm}: ready {ready} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()
