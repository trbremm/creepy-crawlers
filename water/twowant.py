"""Two wants on one cord in the fish (log 2026-12-13, perpendicular channels): steer and vigour share one relay chain.

The fish (fish.py) has a shelf clock ring -> wave chain (y per joint, lag one tick per joint) and a shelf cord carrying steer (lag one tick
per joint). Here the head also has a second want, VIGOUR v (how hard to swim: the wave's amplitude per joint), and both wants ride ONE cord
on quadrature carriers taken from the body's own clock:  cord head = G (s c(t) + v c(t - 4))  (c: the clock ring, period 16, so 4 ticks
is a quarter turn). The wave chain delivers each joint its own copy of c, delayed like the cord, so every joint already holds the phase
reference: joint k reads I = cord_k y_k, Q = cord_k y_k(t - 4), averaged over one period, divided by the averaged y_k^2.
  bend_k = AMP v_k y_k - GS s_k (the fish's hand glue, with the wave scaled by the joint's vigour)
Named scaffolds (hand, not trained): the vigour want at the head (1 while food is in sight, CRUISE otherwise), the 4-tick delays, the
demodulator (product + 16-tick mean + divide). Shelf parts: clock ring, wave chain, bearing/steer seer, and the cord under test.
Arms: two_cords (steer and vigour each on its own shelf cord, no carriers: the ideal), shared_wave (one wrelay_avg_s<i> cord),
      shared_shelf (one relay_avg_s<i> cord), shared_same (one cord, both on c(t): must fail), fixed (vigour 1 always, one cord as fish.py).
  python water/twowant.py [WORLDS] -> water/results/twowant_nj<NJ>.json      env NJ (joints, default 12), MS (densities), SECS"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library')
for p in (HERE, LIB):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(1)
import water as W, vision as VI, compose as CP, finschool as FS, lib
NJ = int(os.environ.get('NJ', '12')); AMP, GS, G, CRUISE, PER = 0.4, 0.12, 0.5, 0.4, 16
MS = [float(v) for v in os.environ.get('MS', '1').split(',')]; SECS = float(os.environ.get('SECS', W.SECS))


class Delay:
    def __init__(self, n, k): self.buf = np.zeros((k, n)); self.i = 0
    def step(self, x): out = self.buf[self.i].copy(); self.buf[self.i] = x; self.i = (self.i + 1) % len(self.buf); return out


class Mean:                                      # a 16-tick moving mean (one carrier period)
    def __init__(self, n): self.buf = np.zeros((PER, n)); self.i = 0
    def step(self, x): self.buf[self.i] = x; self.i = (self.i + 1) % PER; return self.buf.mean(0)


class TwoWantFish:
    def __init__(self, arm, i, m, rng):
        self.arm = arm; mix = dict(clock=['wave_invert_s2', 'wave_invert_s3', 'wave_invert_s2'][i - 1], wave='wave_body_avg_s2')
        self.clock = CP.Ring(FS.get(mix['clock']), 7); self.wave = FS.DChain(FS.get(mix['wave']), NJ, m, rng)
        cord = f'wrelay_avg_s{i}' if arm == 'shared_wave' else f'relay_avg_s{i}'
        self.cord = FS.DChain(FS.get(cord), NJ, m, rng)
        if arm == 'two_cords': self.cord2 = FS.DChain(FS.get(cord), NJ, m, rng)
        self.seer = VI.Seer(f'bearing_s{i}', f'steer_s{i}', 12)
        self.c_prev = torch.zeros(1, 2); self.head = torch.zeros(1, 2); self.head2 = torch.zeros(1, 2)
        self.cq = Delay(1, 4); self.yq = Delay(NJ, 4); self.mI, self.mQ, self.mYI, self.mYQ = Mean(NJ), Mean(NJ), Mean(NJ), Mean(NJ)
        self.sent = []; self.got = []; self.energy = 0.0

    @torch.no_grad()
    def step(self, eye):
        s0 = self.seer.step(eye); v0 = 1.0 if self.arm == 'fixed' else (1.0 if eye.max() > 0.05 else CRUISE)
        c = self.clock.step(); y = self.wave.step(self.c_prev)[0].numpy(); self.c_prev = torch.stack([c, torch.zeros_like(c)], 1)
        cord = self.cord.step(self.head)[0].numpy(); yq = self.yq.step(y)
        if self.arm in ('two_cords', 'fixed'):
            s = cord; v = self.cord2.step(self.head2)[0].numpy() if self.arm == 'two_cords' else np.ones(NJ)
            self.head = torch.tensor([[s0, 0.0]]); self.head2 = torch.tensor([[v0, 0.0]])
        else:
            cI = float(c[0]); cQ = float(self.cq.step(np.array([cI]))[0]) if self.arm != 'shared_same' else cI
            self.head = torch.tensor([[G * (s0 * cI + v0 * cQ), 0.0]])
            refQ = yq if self.arm != 'shared_same' else y
            s = self.mI.step(cord * y) / (G * np.maximum(self.mYI.step(y * y), 1e-3))
            v = self.mQ.step(cord * refQ) / (G * np.maximum(self.mYQ.step(refQ * refQ), 1e-3))
            v = np.clip(v, 0, 1.5); s = np.clip(s, -1.5, 1.5)
        self.sent.append((s0, v0)); self.got.append((s.copy(), v.copy()))
        b = AMP * v * y - GS * s; self.energy += float((b ** 2).sum()); return b


def tracking(f):
    """RMS of what the tail joint decoded against what the head sent, at the best lag (0 to NJ + 24 ticks: cord lag plus the demodulator's mean)"""
    S = np.array(f.sent); Gt = np.array([g[0][-1] for g in f.got]); Gv = np.array([g[1][-1] for g in f.got]); best = (9, 9, 0)
    for lag in range(0, NJ + 25):
        es = np.sqrt(np.mean((Gt[lag + 50:] - S[50:len(S) - lag, 0]) ** 2)); ev = np.sqrt(np.mean((Gv[lag + 50:] - S[50:len(S) - lag, 1]) ** 2))
        if es < best[0]: best = (float(es), float(ev), lag)
    return best[0], best[1]


def day(brain, world_seed):
    rng = np.random.default_rng(world_seed); b = W.fish(NJ); b.reset(th=rng.uniform(0, 2 * np.pi)); food = W.new_food(rng, W.NFOOD); eaten = 0
    for t in range(int(SECS / W.DT)):
        nose = b.nose_world(); eye = VI.ring_eyes(nose, b.th, food, 12); bends = brain.step(eye)
        b.step([bends]); nose = b.nose_world(); d = np.hypot(*(food - nose).T); hit = d < W.EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = W.new_food(rng, int(hit.sum()))
        if np.hypot(b.x, b.y) > W.R_ARENA: r = np.hypot(b.x, b.y); b.x, b.y = b.x * W.R_ARENA / r, b.y * W.R_ARENA / r
    es, ev = tracking(brain)
    return dict(eaten=eaten, dist=round(b.dist, 1), energy=round(brain.energy, 1), steer_rms=es, vigour_rms=ev)


if __name__ == '__main__':
    WORLDS = int(sys.argv[1]) if len(sys.argv) > 1 else 8; ARMS = os.environ.get('ARMS', 'two_cords,shared_wave,shared_shelf,shared_same,fixed').split(',')
    out = []; t0 = time.time()
    for m in MS:
        for arm in ARMS:
            for i in (1, 2, 3):
                for w in range(WORLDS):
                    r = day(TwoWantFish(arm, i, m, np.random.default_rng(7 * w + i)), 3000 + w); out.append(dict(arm=arm, mix=i, m=m, world=w, **r))
                e = [o for o in out if o['arm'] == arm and o['mix'] == i and o['m'] == m]
                print(f"m{m} {arm:13s} mix{i} food {np.mean([o['eaten'] for o in e]):5.1f} energy {np.mean([o['energy'] for o in e]):7.0f} "
                      f"steer rms {np.mean([o['steer_rms'] for o in e]):.3f} vigour rms {np.mean([o['vigour_rms'] for o in e]):.3f} [{time.time() - t0:.0f}s]", flush=True)
            json.dump(out, open(f"{HERE}/results/twowant_nj{NJ}{os.environ.get('TAG', '')}.json", 'w'), indent=1)
