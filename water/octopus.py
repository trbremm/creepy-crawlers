"""The octopus: eight fish tails on one head. Nothing new is trained; every part is the fish's.
  clock ring (wave_invert, n 7) -> one wave chain of 2 n slices (wave_body_avg_s2); arm piece k reads slice 2k (two ticks of lag per piece:
      a hand check showed one tick per piece gives arms of 6 pieces too little of a wavelength to push, 0.4-0.5 m/s against 1.0-1.6)
  eye ring -> bearing -> steer -> cord chain (relay_avg_s3, n slices) -> steer per arm piece
  per arm piece a muscle (hand glue or a fin cell). Arms on the left (anchor y > 0) hear (y, s) through a MIRROR join (m_x -> -m_x: the
  wave turned over, the steer kept), so the two sides beat as mirror images and all arms lean the same way to turn.
  python octopus.py [MIXES] [WORLDS]  (MUSCLE=hand | fin part name) -> results/octo_day_<muscle>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import water as W, fish as F, finschool as FS, lib
import vision as VI
ARMS, NP, SPREAD = 8, 6, 0.6


class OctoBrain:
    def __init__(self, spec, m=1.0, rng=None):
        rng = rng or np.random.default_rng(0); self.spec = spec; self.drive = FS.ShelfDrive(2 * NP, m, rng, dict(clock=spec['clock'], wave=spec['wave'], cord=spec['cord']))
        self.seer = VI.Seer(spec['bearing'], spec['steer'], F.NEYE); ang = np.linspace(-SPREAD, SPREAD, ARMS); self.left = np.repeat(ang > 0, NP)
        mus = spec['muscle']; self.mus = FS.FinMuscles(mus if mus == 'hand' else lib.load(mus), ARMS * NP, m, rng)

    @torch.no_grad()
    def step(self, eye):
        s0 = self.seer.step(eye); y, s = self.drive.step(s0); y = np.tile(y[0::2], ARMS); s = np.tile(s[0::2], ARMS)
        y = np.where(self.left, -y, y); self.s0 = s0                                             # the mirror join on the left arms
        return list(self.mus.step(y, s).reshape(ARMS, NP))


class HandOcto:
    def __init__(self): self.t = 0; self.left = np.repeat(np.linspace(-SPREAD, SPREAD, ARMS) > 0, NP)

    def step(self, eye):
        k = int(np.argmax(eye)); ang = np.remainder(2 * np.pi * k / len(eye) + np.pi, 2 * np.pi) - np.pi; s = float(np.clip(2 * ang / np.pi, -1, 1)) if eye.max() > 0.05 else 0.0
        self.t += 1; y = np.tile(W.hand_wave(self.t, NP, 16, 1.0, 2), ARMS); y = np.where(self.left, -y, y); return list((0.4 * y - 0.12 * s).reshape(ARMS, NP))


def body(): return W.octopus(ARMS, NP, spread=SPREAD)


if __name__ == '__main__':
    MIXES = int(sys.argv[1]) if len(sys.argv) > 1 else 3; WORLDS = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    MUS = os.environ.get('MUSCLE', 'hand'); res = {}; t0 = time.time()
    for name, i in [('hand_twin', None)] + [(f'mix{i}_{MUS}', i) for i in range(1, MIXES + 1)]:
        out = [F.day(HandOcto() if i is None else OctoBrain(F.spec(i, MUS)), 1000 + w, body()) for w in range(WORLDS)]
        res[name] = dict(eaten=[o['eaten'] for o in out], dist=[o['dist'] for o in out]); e = res[name]['eaten']
        print(f'{name:16s} food/min {np.mean(e):5.1f} (min {min(e)} max {max(e)})  swum {np.mean(res[name]["dist"]):6.1f} m  [{time.time() - t0:.0f}s]', flush=True)
    json.dump(res, open(f'{HERE}/results/octo_day_{MUS}.json', 'w'), indent=1)
