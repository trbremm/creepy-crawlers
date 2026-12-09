"""The crab: the library bug's walking machine on a body turned across, plus two claws aimed by a TWIST join on the eye's arrow.
Nothing new is trained.
  Walking: compose.Brain with every part from the shelf (clock ring, wave chain, cord, a leg cell per leg with the angle part's twist,
  eye ring -> bearing -> steer), on walk/milli.py's 4-segment body. The crab's walking line is the bug's body axis: the bug's leg rows
  become the crab's leg pairs front to back, and each foot moves along the walking line, as a crab's legs reach out and pull in.
  So the dynamics ARE the bug's; the drawing turns the carapace across the walking line (the crab walks to its right).
  Claws: the bearing ring's arrow m (the field-port arrow over the eye ring) turns each claw's rest direction by the arrow's angle
  (port.turn with a control arrow, the twist join), limited to +-CLAW_RANGE about the crab's front. A food item is eaten when a claw tip
  is within GRAB of it (the bug eats within 1.5 m of its head; the crab only with its claws).
  python crab.py [WORLDS]  -> results/crab_day.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library')
for p in (HERE, LIB):
    if p not in sys.path: sys.path.insert(0, p)
import compose as CP, vision as VI, port as PT
import milli as M, crawl as C, bug as BG
torch.set_num_threads(1)
NS, CLAW_L, GRAB, CLAW_RANGE = 4, 1.4, 0.6, 1.9
EATHEAD = int(os.environ.get('EATHEAD', '0'))


def spec(i):
    """three all-library mixes (the arena's mixes A and C of library/export_libbug.py with the seer of seed i instead of the seek cell)"""
    legs = [['leg_s2'] * 7 + ['leg_s3'], ['leg_s3', 'leg_s2'] * 4, ['leg_s2'] * 7 + ['leg_s3']][i - 1]
    return dict(segments=NS, clock=dict(part=['wave_invert_s2', 'wave_invert_s3', 'wave_invert_s2'][i - 1], n=7), wave=[['wave_invert_s3', NS]],
                seek=None, seer=dict(bearing=f'bearing_s{i}', steer=f'steer_s{i}', N=12), cord=[['relay_avg_s3', NS]], legs=legs, twist=['angle_s3', 'angle_s2', 'angle_s3'][i - 1])


def claws(e, arrow):
    """two claw shoulders at the crab's front (left of the walking line), each aimed along the eye arrow (twist join), clipped to its range"""
    c, _ = e.shape(); mid = e.to_world(c.mean(0)); fwd = e.th + np.pi / 2                      # crab's front = 90 deg left of the walking line
    ang = np.arctan2(arrow[1], arrow[0]) if np.hypot(*arrow) > 0.05 else np.pi / 2              # the arrow's angle in the walking frame
    rel = np.clip(np.remainder(ang - np.pi / 2 + np.pi, 2 * np.pi) - np.pi, -CLAW_RANGE, CLAW_RANGE)
    tips, sh = [], []
    for side in (-1, 1):
        s = mid + 0.45 * np.array([np.cos(fwd), np.sin(fwd)]) + side * 0.35 * np.array([np.cos(e.th), np.sin(e.th)])
        a = fwd + rel; tips.append(s + CLAW_L * np.array([np.cos(a), np.sin(a)])); sh.append(s)
    return np.array(sh), np.array(tips), rel


@torch.no_grad()
def day(brain, world_seed, secs=60.0, track=False):
    rng = np.random.default_rng(world_seed); e = M.Millipede(NS); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi); food = BG.new_food(rng, BG.NFOOD); eaten = 0; tr = []
    for t in range(int(secs / C.DT)):
        c, _ = e.shape(); mid = e.to_world(c.mean(0)); eye = VI.ring_eyes(mid, e.th, food, 12)
        act, s0 = brain.step(eye, e.a, e.h, e.side, e.sg); *_, info = e.step(act)
        sh, tips, rel = claws(e, brain.seer.m[0].numpy())
        if EATHEAD: hit = np.hypot(*(food - e.to_world(c[0] + np.array([M.SEG / 2, 0]))).T) < BG.EAT          # control: the bug's rule (head, 1.5 m)
        else: d = np.min(np.hypot(*(food[None] - tips[:, None]).transpose(2, 0, 1)), 0); hit = d < GRAB
        if hit.any(): eaten += int(hit.sum()); food[hit] = BG.new_food(rng, int(hit.sum()))
        if track: tr.append((float(mid[0]), float(mid[1])))
    return dict(eaten=eaten, dist=round(float(np.hypot(info['x'], info['y'])), 1))


if __name__ == '__main__':
    WORLDS = int(sys.argv[1]) if len(sys.argv) > 1 else 10; res = {}; t0 = time.time()
    for i in (1, 2, 3):
        out = [day(CP.Brain(spec(i)), 1000 + w) for w in range(WORLDS)]; e = [o['eaten'] for o in out]
        res[f'mix{i}'] = dict(eaten=e, dist=[o['dist'] for o in out]); print(f'crab mix{i} food/min {np.mean(e):5.1f} (min {min(e)} max {max(e)}) [{time.time() - t0:.0f}s]', flush=True)
    json.dump(res, open(f'{HERE}/results/crab_day{"_eathead" if EATHEAD else ""}.json', 'w'), indent=1)
