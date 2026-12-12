"""Write docs/biped/growth-replay.json for the anatomy viewer on the biped page.

Motions (same format as human-spatial-replay.json: 23 world landmarks per frame):
  "Growing up"            neutral stance, g from 0 (toddler) to 1 (adult)
  "Toddler lifts a foot"  live physics, schooled toddler gains, shift-lift-return
  "Grown, same gains"     the same frozen gains on the adult body, no tuning

    python biped/export_growth_js.py --gains biped/results/growth_toddler_s2.json
"""
import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

from growth_support import episode, params_from
from human_spatial_demo import POINTS, points
from spatial_body import SpatialBody


def frame(body):
    lm = points(body)
    return [np.round(lm[p], 4).tolist() for p in POINTS]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--gains', required=True)
    ap.add_argument('--out', type=Path, default=Path(__file__).resolve().parents[1] / 'docs/biped/growth-replay.json')
    ap.add_argument('--seed', type=int, default=900_003)
    a = ap.parse_args()
    theta = json.loads(Path(a.gains).read_text())['theta']
    motions = {}
    grow = []
    for g in np.linspace(0, 1, 25):
        b = SpatialBody(morphology='human', growth=float(g))
        mujoco.mj_forward(b.model, b.data)
        grow.append(frame(b))
    motions['Growing up'] = grow
    for name, g in (('Toddler lifts a foot', 0.0), ('Grown, same gains', 1.0)):
        frames = []
        r = episode(g, params_from(theta), a.seed, 'right', kick=3.0,
                    record=lambda body, t: frames.append(frame(body)), every_T=0.4)
        print(name, r)
        motions[name] = frames
    a.out.write_text(json.dumps({'points': POINTS, 'motions': motions,
                                 'source': {'gains': a.gains, 'seed': a.seed}}, separators=(',', ':')))
    print('wrote', a.out, a.out.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
