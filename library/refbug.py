"""The reference bug (thread "Retrofit the critters bug as reference", 2026-12-12): the critters toy's library bug, whole, at point
densities ½x to 3x, with one shelf swap per arm, so each swap is judged inside the living creature and not only on its bench.

Body and brain as the toy runs them: library/export_libbug.py bugs A, B, C (clock ring, wave chain, seek cell with two eyes, cord chain,
leg cells, a twist join per leg turned by an angle part) turning by bending (library/bendsteer.py arm leaky: the trained follow cell
per joint, legs walk straight). World: bug/bug.py's food arena (20 m disc, 10 food, 60 s), fresh world seeds.

Density: every port.Strip of the brain and of the bender is routed to fieldpart.CloudStrip at density m (fresh cloud per strip and draw,
links averaged, jitter 0.05; 16-point parts thinned or copied as density.DenseStrip does, field parts resampled). D=e is the toy's exact
1x (plain port.Strip, field parts baked once as the toy bakes them). Not on the density path: the eye ring (not used here; the toy's
default eye ring is the old Ribbon kernel) and the body.

Arms (ARMS, comma list):
  cur     the toy's parts
  angle   twist angle_s2/s3 -> angle_field_s2/s3 (same seed)
  ravg    cord relay_s1-3 -> relay_avg_s1-3 (the averaged 16-point relay that superseded it)
  frelay  cord relay_s1-3 -> frelay_L1H3_s1/s3 (field relay; NOT ready: seed 2 fails its bar, so information only)
  clock   clock wave_invert_s2/s3 -> wave_invert_field_s2/s3
  wave    wave chain wave_invert_s2/s3 -> wave_invert_field_s2/s3
  a+b     several swaps at once (e.g. angle+ravg)
KEEP=leg_,wave_ keeps every strip holding such a part at exact 1x while the rest of the brain runs at density m (is the leg the only blocker?).
  BUGS=A,B,C NS=6 DS=e,0.5,1,2,3 DRAWS=3 WORLDS=10 ARMS=cur,angle python library/refbug.py  -> library/results/refbug/<OUT>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('ARM', 'leaky'); os.environ.setdefault('LEGS', '0'); os.environ.setdefault('FOLLOW', 'follow_chain_avg_s3')
import lib, port as PT, fieldpart as FP
import bendsteer as BS
EX = BS.EX                                                    # the export module bendsteer builds its brains from
torch.set_num_threads(int(os.environ.get('THREADS', '1')))

BUGS = os.environ.get('BUGS', 'A,B,C').split(','); NS = int(os.environ.get('NS', '6')); DS = os.environ.get('DS', 'e,0.5,1,2,3').split(',')
DRAWS, WORLDS = int(os.environ.get('DRAWS', '3')), int(os.environ.get('WORLDS', '10')); W0 = int(os.environ.get('W0', '700000'))
ARMS = os.environ.get('ARMS', 'cur,angle,ravg,clock,wave').split(','); OUT = os.environ.get('OUT', 'refbug')
KEEP = [k for k in os.environ.get('KEEP', '').split(',') if k]          # KEEP=leg_: strips holding a part whose name starts so stay exact 1x (a control)

_load = lib.load
FIELD = lambda n: '_field' in n or n.startswith('frelay') or n.startswith('fsum')
BAKE = {'on': False}


def load(name):
    if not FIELD(name): return _load(name)
    fp = FP.load(name)
    return FP.bake(fp) if BAKE['on'] else fp


NAMES = {}                                                            # id(part) -> shelf name, for KEEP


def named_load(name):
    p = load(name); NAMES[id(p)] = name; return p


lib.load = named_load


def use(m, rng):
    """fieldpart.use, but a strip holding a KEEP part stays an exact plain port.Strip"""
    def make(slots, loop=False):
        if any(p is not None and any(NAMES.get(id(p), '').startswith(k) for k in KEEP) for p in slots): return FP._Plain(slots, loop=loop)
        return FP.CloudStrip(slots, m, rng, None, loop=loop)
    PT.Strip = make


def swap_one(d, arm):
    d = dict(d); sd = lambda n: n.rsplit('_s', 1)[1]
    if arm == 'angle': d['twist'] = f'angle_field_s{sd(d["twist"])}'
    elif arm == 'ravg': d['cord'] = [f'relay_avg_s{sd(n)}' for n in d['cord']]
    elif arm == 'frelay': d['cord'] = [f'frelay_L1H3_s{"3" if sd(n) == "2" else sd(n)}' for n in d['cord']]
    elif arm == 'clock': d['clock'] = f'wave_invert_field_s{sd(d["clock"])}'
    elif arm == 'wave': d['wave'] = [f'wave_invert_field_s{sd(n)}' for n in d['wave']]
    elif arm != 'cur': raise ValueError(arm)
    return d


BASE = getattr(EX, 'BUGS_BEFORE_1212', EX.BUGS)                       # the toy's bugs before the 12-12 swaps (export_libbug.py)


def parts(bug, arm):
    d = BASE[bug]
    for a in arm.split('+'): d = swap_one(d, a)
    return d


def run(bug, arm, dens, draw, w):
    d = parts(bug, arm); EX.BUGS['_ref'] = d
    if dens == 'e': FP.plain(); BAKE['on'] = True
    else: BAKE['on'] = False; use(float(dens), np.random.default_rng(100 * draw + 7 + 1000 * w))
    try: return BS.day('_ref', NS, W0 + w)
    finally: FP.plain(); BAKE['on'] = False


def main():
    os.makedirs(f'{HERE}/results/refbug', exist_ok=True); fn = f'{HERE}/results/refbug/{OUT}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    res = []; t0 = time.time()
    for bug in BUGS:
        for dens in DS:
            for arm in ARMS:
                for draw in (range(1) if dens == 'e' else range(DRAWS)):
                    for w in range(WORLDS):
                        r = run(bug, arm, dens, draw, w); res.append(dict(bug=bug, arm=arm, dens=dens, draw=draw, world=w, ns=NS, parts=parts(bug, arm), **r))
                e = [r['eaten'] for r in res if (r['bug'], r['arm'], r['dens']) == (bug, arm, dens)]
                print(f'{bug} d{dens} {arm:12s} food {np.mean(e):6.2f} sd {np.std(e):5.2f} n {len(e)}  {time.time() - t0:.0f}s', flush=True)
                json.dump(res, open(fn, 'w'))
    print('wrote', fn)


if __name__ == '__main__':
    main()
