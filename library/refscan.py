"""The reference bug's scanning antennae (thread "Retrofit the critters bug as reference", 2026-12-12): the toy's scan board
(library/antscan.py Board: trained HOLD -> hand commit -> trained OVERRIDE, both trained parts run as mirror pairs) with the averaged
16-point parts it has now (hold_d97_avg_s<k>, override_avg_s<k>) against the field parts (hold_d97_field_s<k>, override_field_s<k>), inside
the toy's library bug A (export_libbug.py), in antscan.py's wood world (fallen trees and branches in the 20 m food arena), fresh worlds.

Only the two trained scan parts change density (fieldpart.CloudStrip at m, fresh cloud per part and draw); the rest of the bug runs at its
exact 1x, so the swap is judged alone inside the creature. D=e: both parts exact 1x (field parts baked once, as the toy bakes them).
Turning: the legs steer (compose.Brain as antscan.py runs it; the toy's scan works with either turn mode).
  SEEDS=1,2,3 DS=e,0.5,1,2,3 WORLDS=8 BUG=A NS=4 python library/refscan.py  -> library/results/refbug/scan<OUT>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('DECAY', '0.97')                                 # the toy's scan sets (export_libbug.SCANS decay 0.97)
import lib, port as PT, fieldpart as FP, compose as CP
import antscan as AS
import importlib.util as _iu
_sp = _iu.spec_from_file_location('libexport', os.path.join(HERE, 'export_libbug.py')); EX = _iu.module_from_spec(_sp); _sp.loader.exec_module(EX)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
SEEDS = [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]; DS = os.environ.get('DS', 'e,0.5,1,2,3').split(',')
WORLDS, W0, BUG, NS = int(os.environ.get('WORLDS', '8')), int(os.environ.get('W0', '710000')), os.environ.get('BUG', 'A'), int(os.environ.get('NS', '4'))
OUT = os.environ.get('OUT', '')
_load = lib.load
STATE = {'dens': 'e', 'rng': None}


def load(name):
    if '_field' not in name: return _load(name)
    fp = FP.load(name); return FP.bake(fp) if STATE['dens'] == 'e' else fp


lib.load = load
_Pair = AS.PairCell.__init__


def pair_init(self, name):
    """antscan.PairCell, but at density m through a CloudStrip (only the scan parts)"""
    if STATE['dens'] == 'e': return _Pair(self, name)
    m = lib.meta(name); p = lib.load(name); self.lay, self.outs = m['port']['slots'], m['port']['out_slices']
    self.st = FP.CloudStrip([None if x == 'F' else p for x in self.lay], float(STATE['dens']), STATE['rng']); self.h = self.st.zeros(2)


AS.PairCell.__init__ = pair_init


def main():
    fn = f'{HERE}/results/refbug/scan{OUT}.json'; os.makedirs(os.path.dirname(fn), exist_ok=True)
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    res = []; t0 = time.time(); spec = EX.spec(BUG, NS)
    arms = [('none', 'none', 'e')] + [(f'{kind}_s{k}', f'board:hand:{ov}:hold={hd}', d) for d in DS for k in SEEDS
                                     for kind, ov, hd in (('avg', f'override_avg_s{k}', f'hold_d97_avg_s{k}'), ('field', f'override_field_s{k}', f'hold_d97_field_s{k}'))]
    for name, arm, d in arms:
        STATE['dens'] = d
        for w in range(WORLDS):
            STATE['rng'] = np.random.default_rng(1000 * w + 17 + int(10 * float(d if d != 'e' else 1)))
            r = AS.day_wood(CP.Brain(spec), NS, W0 + w, arm); res.append(dict(arm=name, board=arm, dens=d, world=w, bug=BUG, **r))
        e = [x for x in res if (x['arm'], x['dens']) == (name, d)]
        print(f'{name:9s} d{d:4s} food {np.mean([x["eaten"] for x in e]):6.2f} stuck {np.mean([x["stuck"] for x in e]):.3f}  {time.time() - t0:.0f}s', flush=True)
        json.dump(res, open(fn, 'w'))
    print('wrote', fn)


if __name__ == '__main__':
    main()
