"""Memory rung 1b: the BIT school (ribbon/PLAN_basic_volumes.md section 1; log 2026-12-09 08:47 and the entry after it).
Why a school: closing a shelf relay into a ring holds a bit (2 of 5 seeds), but writing it through the shelf override (a ring is a delay
line: a write shorter than one lap leaves a travelling packet, not a uniform bit) gives only 87-95% correct.

Skill: one write field slice inside a tube of n part slices. The write line c is a pulse (sign, size .4-1, 1-8 ticks); every part slice
must then show the bit (arrow x = 0.8 * sign of the last write, 0 before any write) and keep it while c = 0; small flickers |c| <= .15 are
ignored. Mirror pair (out = (g(c) - g(-c)) / 2), averaged links, density 1/2-3x per batch (curriculum: 1x for the first CURR steps).
  SHAPE=ring : the tube closed on itself (slices wrap round; the field slice is one slice of the ring)   <- the shape-matched arm
  SHAPE=chain: open tube, the field slice at one end                                                     <- control
Train: n = 3-6 part slices, episodes of 160 ticks, gaps 10-60. Test (no retraining): n = 3, 4, 8, 16; gaps 60-400 (up to 10x longer
holds) over 2,000 ticks; density 1/2, 1, 2, 3 (jittered); flicker on.
  SHAPE=ring SEED=1 python memory/bitschool.py      -> library/parts/bit_ring_s1.{pt,json}, memory/results/bit_ring_s1.json
  python memory/bitschool.py test NAME"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library')
for p in (LIB, os.path.join(HERE, '..', 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import port as PT, density as DN, lib
DN.KEEP_HEAR = False
SHAPE, SEED, STEPS = os.environ.get('SHAPE', 'ring'), int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '2000'))
CURR, LR, LEVEL = int(os.environ.get('CURR', '500')), float(os.environ.get('LR', '0.01')), 0.8
EMPTY = int(os.environ.get('EMPTY', '1'))     # 1: target 0 before any write (three resting states); 0: not scored (a two-state bit; round 2)
TAG = os.environ.get('TAG', '' if EMPTY else '_b2')
INIT = os.environ.get('INIT', '')
MIND = int(os.environ.get('MIND', '1'))      # test writes last at least MIND ticks (bar v2: 2; the part refuses 1-tick weak writes)
FLICK, FMAX = float(os.environ.get('FLICK', '0.3')), float(os.environ.get('FMAX', '0.15'))   # round 4: FLICK 0.6, FMAX 0.2 (flickers flipped held bits)
GAPMAX, TLEN, SPREAD = int(os.environ.get('GAPMAX', '60')), int(os.environ.get('TLEN', '160')), float(os.environ.get('SPREAD', '1'))   # round 3: GAPMAX 200, TLEN 300, SPREAD 2 (ticks per slice of distance not scored)
MS = [float(v) for v in os.environ.get('MSET', '0.5,0.75,1,2,3').split(',')]; MIRROR = torch.tensor([-1.0, 1.0]); SETTLE = 4      # ticks after a write's last tick not scored (+ distance)
os.makedirs(f'{HERE}/results', exist_ok=True)


def writes(B, T, rng, gap=(10, 61), flick=None, fmax=None, mind=1):
    """c [B, T]; y [B, T] = LEVEL * sign of the last real write (0 before); free [B, T] = ticks since the last real write ended"""
    flick = FLICK if flick is None else flick; fmax = FMAX if fmax is None else fmax
    c = np.zeros((B, T), np.float32); y = np.zeros((B, T), np.float32); free = np.zeros((B, T), np.float32)
    for b in range(B):
        t = int(rng.integers(0, gap[1] // 2)); last_end = -1000; bit = 0.0; k0 = 0
        while t < T:
            d = int(rng.integers(1, 9))
            if rng.random() < flick: c[b, t:t + d] = rng.choice([-1, 1]) * rng.uniform(0.0, fmax)          # flicker: ignored
            else:
                d = max(d, mind); v = rng.choice([-1, 1]) * rng.uniform(0.4, 1.0); c[b, t:t + d] = v
                y[b, k0:t] = bit; free[b, k0:t] = np.arange(k0, t) - last_end
                y[b, t:min(T, t + d)] = bit; free[b, t:min(T, t + d)] = -1                                  # during the write: not scored
                bit = LEVEL * np.sign(v); last_end = t + d - 1; k0 = min(T, t + d)
            t += d + int(rng.integers(*gap))
        y[b, k0:] = bit; free[b, k0:] = np.arange(k0, T) - last_end
        if not EMPTY: free[b, y[b] == 0] = -1
    return torch.tensor(c), torch.tensor(y), torch.tensor(free)


def slots_for(p, n):
    return [None] + [p] * n


def run(st, c, n, noise=0.0):
    """mirror pair; c [B, T] -> arrows x of the n part slices [B, T, n]"""
    B, T = c.shape; h = st.zeros(2 * B); out = []; z = torch.zeros(B)
    for t in range(T):
        f = torch.stack([c[:, t], z], 1)[:, None]; h, ar = st.step(h, torch.cat([f, f * MIRROR], 0), noise); out.append(ar[:, 1:, 0])
    o = torch.stack(out, 1); return 0.5 * (o[:B] - o[B:])


def dist(n):
    """slice distance from the field slice (ring: either way round)"""
    i = np.arange(1, n + 1); return torch.tensor(np.minimum(i, n + 1 - i) if SHAPE_OF['ring'] else i, dtype=torch.float32)


SHAPE_OF = dict(ring=SHAPE == 'ring')


def loss_mask(free, n):
    return (free[:, :, None] >= SETTLE + SPREAD * dist(n)[None, None]).float()


def school():
    import school as SC
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 77); net = SC.Part(SEED)
    if INIT:                                                     # continue a shelf part (round 3 stands on round 2)
        q = lib.load(INIT); lg = lambda v: torch.log(v.clamp(1e-4, 1 - 1e-4) / (1 - v.clamp(1e-4, 1 - 1e-4)))
        with torch.no_grad():
            net.r_raw.copy_(lg(q['r'])); net.z_raw.copy_(lg(q['z'])); net.th.copy_(q['th']); net.B.copy_(q['B']); net.G.copy_(q['G']); net.A.copy_(q['A'].reshape(())); net.base.copy_(q['base'])
    opt = torch.optim.Adam(net.parameters(), lr=LR); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        n = int(rng.integers(3, 7)); c, y, free = writes(32, TLEN, rng, gap=(10, GAPMAX + 1)); m = 1.0 if step <= CURR else float(rng.choice(MS))
        st = DN.DenseStrip(slots_for(net.part(), n), m, True, rng, loop=SHAPE == 'ring'); o = run(st, c, n, PT.NOISE)
        mk = loss_mask(free, n); loss = (((o - y[:, :, None]) ** 2) * mk).sum() / mk.sum()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'bit {SHAPE} s{SEED} step {step} n {n} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = test(p)
    ready = all(v['acc'] >= 0.99 for k, v in sc.items() if k.startswith('m1_') or k.startswith('m2_') or k.startswith('m3_'))
    meta = dict(kind='ring' if SHAPE == 'ring' else 'chain', job='bit', seed=SEED, rule=f'averaged links, density {MS} per batch (1x for the first %d steps)' % CURR,
                pair='mirror pair: out = (g(c) - g(-c)) / 2',
                port=dict(slots=['F'] + ['P'] * 4, loop=SHAPE == 'ring', fields=['(write c, 0)'], outputs=['every part slice: the bit (x = 0.8 sign of the last write, 0 before)'],
                          note='any n: tested 3-16'),
                school=dict(script='memory/bitschool.py', env=dict(FLICK=FLICK, FMAX=FMAX, MSET=MS, INIT=INIT, SHAPE=SHAPE, EMPTY=EMPTY, GAPMAX=GAPMAX, TLEN=TLEN, SPREAD=SPREAD, SEED=SEED, STEPS=STEPS, CURR=CURR, LR=LR), n='3-6', T=160, gaps='10-60',
                            writes='sign, size .4-1, 1-8 ticks; 30% flickers |c| <= .15 (ignored)', hist=hist),
                scores=sc, ready=bool(ready), bar='sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400')
    lib.save(f'bit_{SHAPE}{TAG}_s{SEED}', p, meta); json.dump(meta, open(f'{HERE}/results/bit_{SHAPE}{TAG}_s{SEED}.json', 'w'), indent=1)
    print(f'bit_{SHAPE}{TAG}_s{SEED}', 'ready' if ready else 'NOT READY', json.dumps(sc), flush=True)


@torch.no_grad()
def test(p, shape=None):
    if shape is not None: SHAPE_OF['ring'] = shape == 'ring'
    loop = SHAPE_OF['ring']; out = {}
    for m in (0.5, 1.0, 2.0, 3.0):
        for n in (3, 4, 8, 16):
            c, y, free = writes(64, 2000, np.random.default_rng(500 + n), gap=(60, 401), flick=0.3, fmax=0.15, mind=MIND)
            st = DN.DenseStrip(slots_for(p, n), m, True, np.random.default_rng(int(10 * m) + n), loop=loop); o = run(st, c, n)
            mk = loss_mask(free, n) > 0; yy = y[:, :, None].expand_as(o)
            good = torch.where(yy == 0, o.abs() < 0.3, (torch.sign(o) == torch.sign(yy)) & (o.abs() > 0.3))
            out[f'm{m:g}_n{n}'] = dict(acc=round(float(good[mk].float().mean()), 4), rest=round(float(o[mk & (yy != 0)].abs().mean()), 3))
    return out


@torch.no_grad()
def hold_test(p, T=3000):
    """one write (+ for half the rows, - for the rest), then either quiet or a flicker (|c| <= .15, 1-8 ticks) every 20-60 ticks:
    share of rows still right on every slice at tick 1,000 and 3,000"""
    out = {}; B = 32
    for m in (1.0, 2.0, 3.0):
        for n in (3, 8, 16):
            c = torch.zeros(B, T); c[:16, 5:9] = 0.9; c[16:, 5:9] = -0.9; rng = np.random.default_rng(1); cf = c.clone()
            for b in range(B):
                t = 40
                while t < T:
                    d = int(rng.integers(1, 9)); cf[b, t:t + d] = float(rng.choice([-1, 1]) * rng.uniform(0, 0.15)); t += d + int(rng.integers(20, 61))
            y = torch.where(torch.arange(B) < 16, 1.0, -1.0)[:, None, None]
            for arm, cc in (('quiet', c), ('flicker', cf)):
                st = DN.DenseStrip(slots_for(p, n), m, True, np.random.default_rng(int(10 * m) + n), loop=True); o = run(st, cc, n)
                ok = ((torch.sign(o) == y) & (o.abs() > 0.3)).all(2)
                out[f'{arm}_m{m:g}_n{n}'] = [round(float(ok[:, 999].float().mean()), 3), round(float(ok[:, T - 1].float().mean()), 3)]
    return out


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'hold':
        SHAPE_OF['ring'] = True; nm = sys.argv[2]; r = hold_test(lib.load(nm)); print(nm, json.dumps(r)); json.dump(r, open(f'{HERE}/results/hold_{nm}.json', 'w'), indent=0); sys.exit()
    if len(sys.argv) > 2 and sys.argv[1] == 'test':
        nm = sys.argv[2]; r = test(lib.load(nm), lib.meta(nm)['kind']); print(nm, json.dumps(r))
    else: school()
