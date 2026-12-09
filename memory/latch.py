"""Memory rung 1 (thread "Build memory skills", log 2026-12-09 08:47): memory from shelf parts by OPERATION, no training.

RING BIT: a shelf relay chain of n slices closed into a ring through one join (field slice 0 hears the last slice's arrow x one tick
late). Open strip: the join is the only way round, so a seam on it acts on the whole loop. Even seams (0): a memory bit (two resting
states, +/-). Odd (1 half turn): a clock of period about 2(n + 1).
LATCH: the ring's join is fed by the shelf OVERRIDE cell [F(s), P, F(c)] (s' = clip(s + 2c)): s = the ring's last slice, c = the write
line. c = 0 passes the bit round; a pulse sets it.
  python memory/latch.py ring                -> memory/results/ring.json   (bit and clock at n 4-32, density 1/2-3, every averaged relay)
  python memory/latch.py latch               -> memory/results/latch.json  (random write pulses, 2,000 ticks)"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library')
for p in (LIB, os.path.join(HERE, '..', 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import port as PT, density as DN, lib
DN.KEEP_HEAR = False
os.makedirs(f'{HERE}/results', exist_ok=True)
RELAYS = ['relay_avg_s2', 'relay_avg_s3', 'relay_dens_norm_s1', 'relay_dens_norm_s2', 'relay_dens_norm_s3']
OVERS = ['override_avg_s1', 'override_avg_s2', 'override_avg_s3']
MIRROR = torch.tensor([-1.0, 1.0])                 # the override was schooled as a mirror pair (library/commit.py run_pair)


def strip(slots, m, seed):
    return PT.Strip(slots) if m == 1 else DN.DenseStrip(slots, m, True, np.random.default_rng(seed))


class Ring:
    """relay ring of n slices + its join (slot 0). step(j) with j [B] the join's x value -> arrows x of the n slices [B, n]"""
    def __init__(self, relay, n, m=1.0, seed=0, B=1):
        self.n = n; self.st = strip([None] + [relay] * n, m, seed); self.h = self.st.zeros(B); self.ar = torch.zeros(B, n + 1, 2)

    def last(self): return self.ar[:, self.n, 0]

    def step(self, j):
        self.h, self.ar = self.st.step(self.h, torch.stack([j, torch.zeros_like(j)], 1)[:, None]); return self.ar[:, 1:, 0]


class Latch:
    """ring + override cell on its join. step(c) -> ring read-out [B, n]; read() = mean over the ring's slices"""
    def __init__(self, relay, over, n, m=1.0, seed=0, B=1):
        self.ring = Ring(relay, n, m, seed, B); self.o = strip([None, over, None], m, seed + 1); self.oh = self.o.zeros(2 * B); self.ox = torch.zeros(B)

    def step(self, c):
        s = self.ring.last(); z = torch.zeros_like(c); jx = self.ox            # the override's output one tick ago feeds the join
        f = torch.stack([torch.stack([s, z], 1), torch.stack([c, z], 1)], 1)
        self.oh, oa = self.o.step(self.oh, torch.cat([f, f * MIRROR], 0))     # the override is a mirror pair: (g(f) - g(mirror f)) / 2
        B = c.shape[0]; self.ox = 0.5 * (oa[:B, 1, 0] - oa[B:, 1, 0])
        return self.ring.step(jx)


@torch.no_grad()
def ring_test():
    vs = torch.tensor([-1., -0.6, -0.3, -0.15, 0.15, 0.3, 0.6, 1.]); out = []
    for name in RELAYS:
        p = lib.load(name)
        for n in (4, 8, 16, 32):
            for m in (0.5, 1.0, 2.0, 3.0):
                for seam in (None, 'half'):
                    R = Ring(p, n, m, int(10 * m) + n, len(vs)); rec = []
                    for t in range(800):
                        j = vs if t < n + 6 else PT.turn(torch.stack([R.last(), torch.zeros(len(vs))], 1), seam)[:, 0]
                        rec.append(R.step(j)[:, n // 2].clone())
                    rec = torch.stack(rec, 1).numpy()
                    if seam is None:
                        end = rec[:, -1]; kept = [bool(np.sign(e) == np.sign(v) and abs(e) > 0.3) for e, v in zip(end, vs.numpy())]
                        row = dict(relay=name, n=n, m=m, op='bit', kept_strong=sum(kept[i] for i in (0, 1, 6, 7)) / 4, kept_all=sum(kept) / 8,
                                   rest=round(float(np.abs(end[[0, 7]]).mean()), 3))
                    else:
                        r = rec[7, 300:]; zc = np.where(np.diff(np.sign(r)) != 0)[0]; per = float(2 * np.mean(np.diff(zc))) if len(zc) > 3 else 0.0
                        row = dict(relay=name, n=n, m=m, op='clock', amp=round(float(np.abs(r).max()), 3), period=round(per, 2), expect=2 * (n + 1))
                    out.append(row); print(json.dumps(row), flush=True)
    json.dump(out, open(f'{HERE}/results/ring.json', 'w'), indent=0)


def pulses(B, T, rng, cmin=0.3, cmax=1.0):
    """write pulses: sign random, size cmin-cmax, 2-10 ticks, gaps 60-400 -> c [B, T], teacher (sign of the last write) [B, T], fresh mask"""
    c = np.zeros((B, T), np.float32); y = np.zeros((B, T), np.float32); since = np.full((B, T), 10 ** 6)
    for b in range(B):
        t = int(rng.integers(5, 40)); last = 0.0; tl = -10 ** 6
        while t < T:
            d = int(rng.integers(2, 11)); v = rng.choice([-1, 1]) * rng.uniform(cmin, cmax); c[b, t:t + d] = v; t2 = t + d + int(rng.integers(60, 401))
            y[b, t:] = np.sign(v); since[b, t:] = np.arange(T - t); t = t2
    return torch.tensor(c), torch.tensor(y), torch.tensor(since)


@torch.no_grad()
def latch_test():
    out = []; T = 2000; B = 32
    for rn in ('relay_avg_s3', 'relay_dens_norm_s2', 'relay_dens_norm_s3'):
        for on in OVERS:
            for n in (4, 8, 16, 32):
                for m in (0.5, 1.0, 2.0, 3.0):
                    c, y, since = pulses(B, T, np.random.default_rng(100 + n))
                    L = Latch(lib.load(rn), lib.load(on), n, m, int(10 * m) + n, B); rec = []
                    for t in range(T): rec.append(L.step(c[:, t]).mean(1))
                    o = torch.stack(rec, 1); ok = (since > n + 12) & (y != 0)
                    acc = float(((torch.sign(o) == y) & (o.abs() > 0.2))[ok].float().mean())
                    row = dict(relay=rn, over=on, n=n, m=m, acc=round(acc, 4), rest=round(float(o[ok].abs().mean()), 3))
                    out.append(row); print(json.dumps(row), flush=True)
    json.dump(out, open(f'{HERE}/results/latch.json', 'w'), indent=0)


@torch.no_grad()
def weakest():
    """the weakest write that flips a held bit: pulse -v for d ticks against a bit held at +"""
    out = []
    for rn in ('relay_avg_s3', 'relay_dens_norm_s2', 'relay_dens_norm_s3'):
        for on in OVERS:
            for n in (8, 16):
                vs = torch.tensor([0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 0.75, 1.0]); res = {}
                for d in (1, 3, 10):
                    L = Latch(lib.load(rn), lib.load(on), n, 1.0, 0, len(vs))
                    for t in range(300 + d + 3 * n + 40):
                        c = torch.ones(len(vs)) if t < 6 else (-vs if 300 <= t < 300 + d else torch.zeros(len(vs)))
                        o = L.step(c).mean(1)
                    flipped = (o < -0.2).numpy(); res[f'd{d}'] = float(vs[flipped].min()) if flipped.any() else None
                row = dict(relay=rn, over=on, n=n, **res); out.append(row); print(json.dumps(row), flush=True)
    json.dump(out, open(f'{HERE}/results/latch_weakest.json', 'w'), indent=0)


if __name__ == '__main__':
    dict(ring=ring_test, latch=latch_test, weakest=weakest)[sys.argv[1]]()
