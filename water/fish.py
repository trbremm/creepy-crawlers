"""The fish: a swimming body (water.py) run by shelf parts joined through the standard port (library/compose.py, library/vision.py).
  clock ring (wave_invert, n = 7, period 16 ticks) -> wave chain (wave_body_avg_s2, one slice per joint) -> per joint a MUSCLE -> bend
  eye ring (12 ommatidia) -> bearing ring -> arrow -> steer part -> steer s0 -> cord chain (relay_avg_s3) -> per joint steer s
MUSCLE: 'hand' = the hand glue bend = AMP y - GS s (s > 0 = turn left, and a positive bend turns the fish right);
        a fin cell name = the fin school's part (water/finschool.py): a cell [F(y, s), P, P], bend = FAMP * arrow x of slice 1.
Hand twin (brain 'hand'): hand_wave bends and a hand seek (steer = clipped angle to the brightest food in sight).
  python fish.py [MIXES] [WORLDS]  -> results/fish_day.json"""
import os, sys, json, math, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library')
for p in (HERE, LIB):
    if p not in sys.path: sys.path.insert(0, p)
import water as W
import port as PT, lib, compose as CP, vision as VI
torch.set_num_threads(1)
AMP, GS, CLOCK_N, NJ, NEYE = 0.4, 0.12, 7, 8, 12
FAMP = 0.4 / 0.75                                            # = finschool.FAMP (its teacher is 0.75 (y - 0.3 s))
os.makedirs(f'{HERE}/results', exist_ok=True)


class Muscles:
    """per joint: (wave y, steer s) -> bend. 'hand' or a fin cell (one copy per joint, batched)"""
    def __init__(self, kind, n, flip=None):
        self.kind, self.n = kind, n; self.flip = np.ones(n) if flip is None else np.asarray(flip, float)   # flip -1: the joint hears (y, s) through a half turn
        if kind != 'hand': self.cell = CP.Cell(kind, n)

    def step(self, y, s):
        y, s = np.asarray(y) * self.flip, np.asarray(s) * self.flip
        if self.kind == 'hand': b = AMP * y - GS * s
        else: b = FAMP * self.cell.step(torch.tensor(np.stack([y, s], 1)[:, None], dtype=torch.float32))[:, 0].numpy()   # FAMP: the fin school's scale
        return b * self.flip


class FishBrain:
    """m: point density of the averaged parts (wave chain, cord, fin cells); the clock ring and the eye stay at 1x (old summed parts)"""
    def __init__(self, spec, nj=NJ, m=1.0, rng=None):
        import finschool as FS
        rng = rng or np.random.default_rng(0); self.spec = spec; self.t = 0
        self.drive = FS.ShelfDrive(nj, m, rng, dict(clock=spec['clock'], wave=spec['wave'], cord=spec['cord']))
        self.seer = VI.Seer(spec['bearing'], spec['steer'], NEYE); mus = spec['muscle']
        self.mus = Muscles('hand', nj) if mus == 'hand' else FS.FinMuscles(lib.load(mus), nj, float(os.environ.get('FINM', m)), rng)   # FINM: fins at their own density (diagnostic, log 2026-12-09 integration)

    @torch.no_grad()
    def step(self, eye):
        s0 = self.seer.step(eye); y, s = self.drive.step(s0); self.y, self.s, self.s0 = y, s, s0; self.t += 1
        return self.mus.step(y, s)


class HandFish:
    def __init__(self, nj=NJ): self.t, self.nj = 0, nj

    def step(self, eye):
        k = int(np.argmax(eye)); ph = 2 * np.pi * k / len(eye); ang = np.remainder(ph + np.pi, 2 * np.pi) - np.pi
        s = float(np.clip(2 * ang / np.pi, -1, 1)) if eye.max() > 0.05 else 0.0; self.t += 1; self.s0 = s
        return W.hand_wave(self.t, self.nj, 2 * (CLOCK_N + 1), AMP, 1) - GS * s


def day(brain, world_seed, body=None, secs=W.SECS, track=False):
    rng = np.random.default_rng(world_seed); b = body or W.fish(); b.reset(th=rng.uniform(0, 2 * np.pi)); food = W.new_food(rng, W.NFOOD); eaten = 0; tr = []
    for t in range(int(secs / W.DT)):
        nose = b.nose_world(); eye = VI.ring_eyes(nose, b.th, food, NEYE); bends = brain.step(eye)
        b.step(bends if isinstance(bends, list) else [bends]); nose = b.nose_world()
        d = np.hypot(*(food - nose).T); hit = d < W.EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = W.new_food(rng, int(hit.sum()))
        if np.hypot(b.x, b.y) > W.R_ARENA:                                   # the pond's edge: pushed back in (no wall model)
            r = np.hypot(b.x, b.y); b.x, b.y = b.x * W.R_ARENA / r, b.y * W.R_ARENA / r
        if track: tr.append((b.x, b.y))
    return dict(eaten=eaten, dist=round(b.dist, 1), track=tr) if track else dict(eaten=eaten, dist=round(b.dist, 1))


def spec(i, muscle='hand'):
    """mix i (1-3): seer seed i, clock and wave from the shelf"""
    pk = lambda v: (v.split(',')[(i - 1) % len(v.split(','))]).format(i=i)
    wave = pk(os.environ.get('WAVE', 'wave_body_avg_s2')); cord = pk(os.environ.get('CORD', 'relay_avg_s3'))   # WAVE / CORD: one name, or a comma list per mix (e.g. WAVE=wave_body_field_s{i}; field parts, log 2026-12-09 11:29)
    return dict(clock=['wave_invert_s2', 'wave_invert_s3', 'wave_invert_s2'][i - 1], wave=wave, cord=cord,
                bearing=f'bearing_s{i}', steer=f'steer_s{i}', muscle=muscle)


if __name__ == '__main__':
    MIXES = int(sys.argv[1]) if len(sys.argv) > 1 else 3; WORLDS = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    MUS = os.environ.get('MUSCLE', 'hand'); TAG = os.environ.get('TAG', ''); res = {}; t0 = time.time()
    arms = [('hand_twin', None)] + [(f'mix{i}_{MUS}', i) for i in range(1, MIXES + 1)]
    for name, i in arms:
        out = [day(HandFish() if i is None else FishBrain(spec(i, MUS)), 1000 + w) for w in range(WORLDS)]
        res[name] = dict(eaten=[o['eaten'] for o in out], dist=[o['dist'] for o in out]); e = res[name]['eaten']
        print(f'{name:16s} food/min {np.mean(e):5.1f} (min {min(e)} max {max(e)})  swum {np.mean(res[name]["dist"]):6.1f} m  [{time.time() - t0:.0f}s]', flush=True)
    json.dump(res, open(f'{HERE}/results/fish_day_{MUS}{TAG}.json', 'w'), indent=1)
