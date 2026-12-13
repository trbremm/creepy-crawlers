"""Trace the legs inside the critters library bug at ½x vs 1x (thread "Retrofit the critters bug as reference", owner 12-13:
"We need to understand why" the best field leg fails at ½x). Only the legs are at density M (bug_density MODS=legs SWAP=legs), the rest
of the bug is the exact 1x bug, so any change in gait comes from the leg cells.

Per world it records, every tick and every leg: the two fields the leg hears ((wave, steer) through its side's half turn; own (swing
angle / AMAX, 2 lift - 1)) and its two outputs (swing speed, lift speed), plus the body's heading and position. Summaries:
  food, dist, turn  : eaten, distance from start, mean |heading rate| (rad/s) and signed heading rate (circling)
  out bias / sd     : mean and spread of each output (swing, lift) over legs and time
  lock              : correlation of a leg's swing output with its wave input at the best lag (how well the leg follows the wave)
  amp, duty         : swing angle range (rad) and fraction of time lifted (h > 0.5)
  lr                : mean swing output of left legs minus right legs (in body frame; a steady difference turns the bug)
  CLOUDS=500000,500001: those cloud seeds crossed with every world (does the gait follow the cloud or the world?)
  BUG=A M=0.5 WORLDS=10 WBASE=500000 LEGPART=leg_field_half2_s3 python library/legtrace.py -> library/results/legtrace/<tag>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('MODS', 'legs'); os.environ.setdefault('SWAP', 'legs'); os.environ.setdefault('LEGPART', 'leg_field_half2_s3')
import bug_density as BD
BG = BD.BG; Mi, C, SK = BG.M, BG.C, BG.SK
ROT = os.environ.get('ROT', '')   # a fixed rotation (rad) of every field part's sample instead of a random one: does the place of the points pick the gait?
if ROT:
    _sample = BD.FP.FieldPart.sample
    class _FixedRot:
        def __init__(self, rng): self.rng = rng
        def uniform(self, a, b, *k): return float(ROT) if not k else self.rng.uniform(a, b, *k)
        def __getattr__(self, n): return getattr(self.rng, n)
    BD.FP.FieldPart.sample = lambda self, n, rng, even=True: _sample(self, n, _FixedRot(rng), even)
SAVE_T = int(os.environ.get('SAVE_T', '0'))   # 1: keep the raw per-tick arrays (large)


@torch.no_grad()
def traced_day(brain, ns, world_seed):
    rng = np.random.default_rng(world_seed); e = Mi.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    food = BG.new_food(rng, BG.NFOOD); eaten = 0; steps = int(BG.SECS / C.DT)
    A, H, OUT, TH, XY, WV, ST = [], [], [], [], [], [], []
    for t in range(steps):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([Mi.SEG / 2, 0])); eye = SK.eyes(head, e.th, food)
        a0, h0 = np.array(e.a, float).copy(), np.array(e.h, float).copy()
        act, s0 = brain.step(eye, e.a, e.h, e.side, e.sg)
        y = brain.wave.prev[0, brain.wave.seg, 0].numpy()[e.sg] if hasattr(brain.wave, 'seg') else np.zeros(2 * ns)
        *_, info = e.step(act)
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = BG.new_food(rng, int(hit.sum()))
        A.append(a0); H.append(h0); OUT.append(np.array(act, float)); TH.append(float(e.th)); XY.append(head.copy()); WV.append(y * e.side); ST.append(s0)
    A, H, OUT, TH, WV = map(np.array, (A, H, OUT, TH, WV)); side = np.array(e.side, float)
    return dict(eaten=eaten, dist=float(np.hypot(info['x'], info['y'])), A=A, H=H, OUT=OUT, TH=TH, XY=np.array(XY), WV=WV, side=side, ST=np.array(ST))


def lock(x, y, maxlag=40):
    """best |corr| of x(t) with y(t - lag) over lags 0..maxlag, and that lag"""
    best, bl = 0.0, 0
    for L in range(maxlag + 1):
        a, b = x[L:], y[:len(y) - L]
        if a.std() < 1e-9 or b.std() < 1e-9: continue
        r = np.corrcoef(a, b)[0, 1]
        if abs(r) > abs(best): best, bl = r, L
    return float(best), bl


def summary(r):
    T0 = len(r['TH']) // 5                                   # skip the first fifth (start-up)
    A, H, O, TH, WV, side = r['A'][T0:], r['H'][T0:], r['OUT'][T0:], r['TH'][T0:], r['WV'][T0:], r['side']
    rate = np.diff(np.unwrap(TH)) / C.DT; nl = A.shape[1]
    locks = [lock(O[:, i, 0], WV[:, i]) for i in range(nl)]
    left, right = side > 0, side < 0
    k = max(1, int(round(1.0 / C.DT))); sm = lambda x: np.convolve(x, np.ones(k) / k, 'valid')   # 1 s means
    st, hr = sm(r['ST'][T0:-1]), sm(rate); sg = float(np.polyfit(st, hr, 1)[0]) if st.std() > 1e-9 else 0.0   # heading rate per unit steer
    rc = float(np.corrcoef(st, hr)[0, 1]) if st.std() > 1e-9 and hr.std() > 1e-9 else 0.0
    xy = np.array(r['XY'])[T0:]; speed = float(np.hypot(*np.diff(xy, axis=0).T).sum() / (len(xy) * C.DT))   # head path length per second
    g = H < 0.5; sw = O[:, :, 0] * side[None]                                  # swing speed in one frame for both sides
    push = float(sw[g].mean() - sw[~g].mean()) if g.any() and (~g).any() else 0.0   # swing while on the ground minus while lifted: the stroke's sign and size
    return dict(food=r['eaten'], speed=speed, push=push, dist=r['dist'], turn_abs=float(np.abs(rate).mean()), turn=float(rate.mean()),
                swing_bias=float(O[:, :, 0].mean()), swing_sd=float(O[:, :, 0].std()), lift_bias=float(O[:, :, 1].mean()), lift_sd=float(O[:, :, 1].std()),
                swing_bias_leg=O[:, :, 0].mean(0).round(3).tolist(), lift_bias_leg=O[:, :, 1].mean(0).round(3).tolist(),
                lock=float(np.mean([abs(l[0]) for l in locks])), lock_leg=[round(l[0], 3) for l in locks], lag_leg=[l[1] for l in locks],
                amp=float((A.max(0) - A.min(0)).mean()), amp_leg=(A.max(0) - A.min(0)).round(3).tolist(),
                duty=float((H > 0.5).mean()), duty_leg=(H > 0.5).mean(0).round(3).tolist(),
                lr=float(O[:, left, 0].mean() - O[:, right, 0].mean()), steer_sd=float(r['ST'].std()), steer_gain=sg, steer_r=rc)


def main():
    bug, m, W, W0 = os.environ.get('BUG', 'A'), float(os.environ.get('M', '0.5')), int(os.environ.get('WORLDS', '10')), int(os.environ.get('WBASE', '500000'))
    BD.BUG, BD.M = bug, m
    sp = BD.make_spec(bug, BD.NS, BD.SWAP); out = []; t0 = time.time()
    clouds = [int(c) for c in os.environ.get('CLOUDS', '').split(',') if c]   # cloud seeds crossed with every world (default: the world's own cloud)
    for w in range(W):
      ws = W0 + w
      for cs in (clouds or [None]):
        rng = np.random.default_rng((ws if cs is None else cs) + int(7919 * m))
        br = BD.DBrain(sp, m, BD.MODS, rng); r = traced_day(br, BD.NS, ws); s = summary(r); s['world'] = ws; s['cloud'] = ws if cs is None else cs; out.append(s)
        if SAVE_T: np.savez_compressed(f'{HERE}/results/legtrace/raw_{bug}_m{m:g}_{ws}.npz', **{k: v for k, v in r.items() if isinstance(v, np.ndarray)})
        print(f'{bug} m{m:g} w{ws} c{s["cloud"]}: food {s["food"]:2d} speed {s["speed"]:.3f} push {s["push"]:+.3f} dist {s["dist"]:5.1f} turn {s["turn"]:+.3f} |{s["turn_abs"]:.3f}| swing {s["swing_bias"]:+.3f}±{s["swing_sd"]:.3f} '
              f'lift {s["lift_bias"]:+.3f}±{s["lift_sd"]:.3f} lock {s["lock"]:.2f} amp {s["amp"]:.2f} duty {s["duty"]:.2f} lr {s["lr"]:+.3f} sgain {s["steer_gain"]:+.3f} r {s["steer_r"]:+.2f}', flush=True)
    tag = f'{BD.LEGPART}_{bug}_m{m:g}_{"-".join(BD.MODS)}{"_" + os.environ["OUT"] if os.environ.get("OUT") else ""}'
    json.dump(dict(bug=bug, m=m, legpart=BD.LEGPART, mods=BD.MODS, specs=BD.SPECS, worlds=out), open(f'{HERE}/results/legtrace/{tag}.json', 'w'), indent=1)
    print(f'{tag}: food {np.mean([s["food"] for s in out]):.2f} ({time.time() - t0:.0f}s)')


os.makedirs(f'{HERE}/results/legtrace', exist_ok=True)
if __name__ == '__main__':
    main()
