"""Two spirals of opposite handedness inside the cylinder (owner, 2026-12-06 23:03: "two spirals in opposite handiness connected
(still a cilinder as the volume base shape)"; 23:04: "We can use lessons from moire to shape the spirals").

The neurons sit on two helices round the axis of the same cylinder (radius 1): strand A turns one way, strand B the other way.
They are 'connected' only by nearness: where the strands pass close to each other the points hear each other. As everywhere in
this folder, THERE ARE NO LINKS: the strength between two points is the shared function of their separation (ribbon.Ribbon.weights:
4 distance bands, plus the axis term if AXIS=1). The geometry is fixed (positions are NOT learned here); what is learned is the
distance curve and, per strand (not per point), a bias, an input gain and an answer weight. So every neuron on a strand runs the
same rule, and A and B differ only in where they sit and which way they turn.

PITCH sets the turns per slice of the two strands:
  same  : A 1/4, B 1/4   (pitch 4 slices each; crossings every 2 slices, always at the same two angles)
  moire : A 1/4, B 5/16  (pitches 4 and 3.2: crossings every 1.78 slices, and the angle where they cross drifts slowly,
                          beat period 16 slices, the training length)
  moire8: A 1/4, B 3/8   (pitches 4 and 2.67: crossings every 1.6 slices, beat period 8 slices)
Strand radius RAD (0.6); 8 points per strand per slice. Loop lengths 16, 32, 64, 128 hold whole turns of both strands.
Task and scoring: wave.py (continue three waves over the unseen part of the ribbon).

  PITCH=moire LOOP=1 AXIS=0 SEED=1 python spiral.py   -> results/spiral_moire_L1_A0_s1.json
"""
import os, sys, json, time, math
os.environ.setdefault('K', '16')
import numpy as np, torch, warnings
warnings.filterwarnings('ignore'); torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ribbon as RB, wave as WV
assert RB.K == 16
PITCH = os.environ.get('PITCH', 'moire'); RAD = float(os.environ.get('RAD', 0.6)); M = 8
TURNS = dict(same=(0.25, 0.25), moire=(0.25, 5 / 16), moire8=(0.25, 3 / 8))[PITCH]
NAME = f'spiral_{PITCH}_L{WV.LOOP}_A{WV.AXIS}_s{WV.SEED}{WV.TAG}'

class Spiral(RB.Ribbon):
    def __init__(self, seed):
        torch.nn.Module.__init__(self); g = torch.Generator().manual_seed(seed)
        self.fa = torch.nn.Parameter(0.3 * torch.randn(4, generator=g))
        self.ga = torch.nn.Parameter(0.3 * torch.randn(4, generator=g) * RB.AXIS)
        self.sbias = torch.nn.Parameter(0.1 * torch.randn(2, generator=g))
        self.sgin = torch.nn.Parameter(0.5 * torch.randn(2, 2, generator=g))
        self.sro = torch.nn.Parameter(0.5 * torch.randn(2, generator=g)); self.c = torch.nn.Parameter(torch.zeros(1))
        self.strand = torch.arange(16) // M          # slot k: strand k // 8, step k % 8 along it
    bias = property(lambda s: s.sbias[s.strand]); gin = property(lambda s: s.sgin[s.strand]); ro = property(lambda s: s.sro[s.strand])
    def points(self, T):
        z = (torch.arange(T)[:, None] + (torch.arange(16) % M + 0.5)[None] / M).float()        # (T,16)
        turns = torch.tensor(TURNS)[self.strand] * torch.where(self.strand == 0, 1.0, -1.0)  # A right-handed, B left-handed
        th = 2 * math.pi * turns * z
        return torch.stack([RAD * torch.cos(th), RAD * torch.sin(th), z], -1).reshape(T * 16, 3)

if __name__ == '__main__':
    torch.manual_seed(WV.SEED); g = torch.Generator().manual_seed(WV.SEED + 100)
    net = Spiral(WV.SEED); opt = torch.optim.Adam(net.parameters(), lr=WV.LR); H = WV.TTRAIN - WV.V; hist = []; t0 = time.time()
    for step in range(1, WV.STEPS + 1):
        a, ph = WV.patterns(g, WV.BATCH); S = int(torch.randint(2 * H, 3 * H + 1, (1,), generator=g))
        (o1, o2), y, shown = WV.run(net, a, ph, WV.TTRAIN, [S, S + 8], noise=WV.NOISE)
        hid = shown == 0
        loss = sum(((o - y.detach()) ** 2)[:, hid].mean() for o in (o1, o2)) / 2 / (y ** 2).mean().detach()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, loss=loss.item())); print(f'{NAME} step {step} kept {1 - loss.item():.3f} {time.time() - t0:.0f}s', flush=True)
    ev = WV.evaluate(net, torch.Generator().manual_seed(999))
    for T, r in ev.items():
        print(f'{NAME} test {T} slices: kept ' + ' '.join(f'{k} {v:.2f}' for k, v in r['S'].items()) + f' | +20: {r["S+20"]["all"]:.2f} | scales ' + ' '.join(f'{v:.2f}' for v in r['scale_kept']) + f' | moving {r["moving"]:.3f}', flush=True)
    json.dump(dict(name=NAME, pitch=PITCH, turns=TURNS, rad=RAD, loop=WV.LOOP, axis=WV.AXIS, seed=WV.SEED, steps=WV.STEPS, hist=hist, test=ev,
                   params={k: v.tolist() for k, v in net.state_dict().items()}, minutes=(time.time() - t0) / 60),
              open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
