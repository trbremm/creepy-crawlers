"""Grow the toddler with live tuning: at each size, re-learn the body sense, then keep schooling the gains
on the toddler's own senses (sensed COM position + pressure velocity), then test on fresh worlds.

Owner 2026-12-12: "train a toddler body first and then grow it by design with live tuning".
At each growth step (g = 0 -> .25 -> .5 -> .75 -> 1):
  1. practice: the scaffold with the ORIGINAL toddler gains and ideal senses holds the body (a parent's hand)
     while the body sense re-learns from the soles (240 T, plasticity reopened);
  2. school: the nine gains continue by ES for a few generations with the new sense in the loop;
  3. test: fresh worlds (900000-900007 x 2 sides), the new gains on the new sense, and the same gains on
     the PREVIOUS size's sense (did live tuning of the sense matter?).

    python biped/growth_live.py --seed 1 --gens 6 --out biped/results/growth_live_s1.json
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np

if __package__:
    from . import growth_school as GSch
    from . import growth_sense as GS
    from .growth_support import episode, params_from
else:
    import growth_school as GSch
    import growth_sense as GS
    from growth_support import episode, params_from

R = Path(__file__).with_name('results')


def test(g, theta, Wmap, seeds, vel='lipm', parts=0, m=1.0):
    p = params_from(theta)
    import os
    os.environ.setdefault('SUMPART', 'fsum_L1H3_s{seed}')
    try:
        from . import board
    except ImportError:
        import board

    def mk(body):
        S = GS.BodySense(len(Wmap[0]), Wmap)
        S.vel = vel
        return S.bind(body)
    res = [episode(g, p, s, side, kick=3.0, sense=mk, scale=2.0,
                   adders=(lambda s=s: board.make_adders('part', 2, seed=parts, m=m, rng=np.random.default_rng(s + 29)))
                   if parts else None) for s in seeds for side in GS.SIDES]
    return {'recovered': sum(r['recovered'] for r in res), 'lifted': sum(r['lifted'] for r in res), 'n': len(res)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--gens', type=int, default=6, help='ES generations at each size')
    ap.add_argument('--practice_T', type=float, default=240.0)
    ap.add_argument('--stages', default='0,0.25,0.5,0.75,1')
    ap.add_argument('--parts', action='store_true', help='school and test with shelf adder fsum_L1H3_s<seed> at scale 2')
    ap.add_argument('--keep', action='store_true', help='after each size, keep the best of all gain sets so far on selection worlds (700000+)')
    ap.add_argument('--getup', action='store_true', help='practice: after a fall get up and practise on (default: practice ends at the first fall)')
    ap.add_argument('--tilt_deg', type=float, default=None, help='practice: the sense learns only while the pelvis tilts less than this (default: always)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = Path(a.out)
    s = a.seed
    if a.parts:
        GSch.PARTS, GSch.SCALE = s, 2.0
    scaffold = json.loads((R / f'growth_toddler_s{s}.json').read_text())['params']
    theta = np.array(json.loads((R / f'growth_toddler_s{s}_senselipm.json').read_text())['theta'])
    Wmap = json.loads((R / f'sense_toddler_lifts2_s{s}.json').read_text())['map']
    seeds = [900000 + i for i in range(8)]
    rows, t0, falls = [], time.time(), {}
    ckpt = out.with_suffix('.ckpt.json')  # restart-safe: one row per finished size; a rerun resumes after it
    if ckpt.exists():
        c = json.loads(ckpt.read_text())
        rows, falls = c['rows'], c['falls']
        theta, Wmap = np.array(rows[-1]['theta']), rows[-1]['map']
    log = open(out.with_suffix('.jsonl'), 'a')
    for k, g in enumerate(float(x) for x in a.stages.split(',')):
        if k < len(rows):
            continue
        prev = Wmap
        if g > 0:
            sense = GS.BodySense(len(Wmap[0]), Wmap)
            sense.P = np.eye(sense.P.shape[0]) * 0.1
            sense, hist, _ = GS.practice(g, 8000 + 10 * s + k, a.practice_T, sense=sense, p=scaffold,
                                         force_open=True, lifts=True, get_up=a.getup,
                                         learn_tilt=a.tilt_deg)
            falls[str(g)] = [h['T'] for h in hist if h.get('fallen')]
            Wmap = sense.Wm.tolist()
        GSch.SENSE = (f'live stage {g}', 'lipm', Wmap)
        theta, hist = GSch.es(theta, lambda gen, g=g: g, a.gens, 100 * s + k, .15, .10, 6, 4, log)
        kept = None
        if a.keep:  # memory of skills: the school's step can be worse than a set it had; pick on selection worlds
            pool = [theta] + [np.array(r['theta']) for r in rows]
            sel = [700000 + 10 * k + i for i in range(6)]
            scores = [np.mean([GSch.score(r) for r in GSch.evaluate(th, g, sel)]) for th in pool]
            best = int(np.argmax(scores))
            kept = {'scores': [round(float(x), 3) for x in scores], 'chosen': best}
            theta = pool[best]
        row = {'g': g, 'theta': theta.tolist(), 'params': params_from(theta), 'kept': kept,
               'train_fit': hist[-1]['mean_fit'] if hist else None,
               'own_sense': test(g, theta, Wmap, seeds),
               'previous_size_sense': test(g, theta, prev, seeds) if g > 0 else None,
               'ideal_senses': test(g, theta, Wmap, seeds, vel='ideal'),
               'parts': {str(m): test(g, theta, Wmap, seeds, parts=s, m=m)['recovered'] for m in (.5, 1.0, 2.0, 3.0)}
               if a.parts else None,
               'map': Wmap, 'minutes': round((time.time() - t0) / 60, 1)}
        rows.append(row)
        ckpt.write_text(json.dumps({'rows': rows, 'falls': falls}))
        print(json.dumps({k2: v for k2, v in row.items() if k2 not in ('map', 'theta', 'params')}), flush=True)
    with out.open('x') as fh:
        json.dump({'seed': s, 'getup': a.getup, 'tilt_deg': a.tilt_deg, 'practice_falls': falls, 'keep': a.keep, 'parts': a.parts, 'scale': 2.0 if a.parts else None, 'gens_per_size': a.gens, 'practice_T': a.practice_T, 'vel': 'lipm',
                   'scaffold_gains': f'growth_toddler_s{s}.json', 'start_gains': f'growth_toddler_s{s}_senselipm.json',
                   'start_map': f'sense_toddler_lifts2_s{s}.json', 'test_seeds': seeds, 'rows': rows}, fh, indent=1)


if __name__ == '__main__':
    main()
