"""Export the water creatures for the browser (docs/water/) and record Python reference runs for the parity check (water/web/water_test.js).
  python water/export_js.py   -> water/web/water_parts.json (libbug format: shelf parts + fin cells), water/results/js_ref_<creature>.json
Nothing is trained here."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import water as W, fish as F, octopus as O, crab as CR, lib, vision as VI
import compose as CP, milli as M, crawl as C, bug as BG
torch.set_num_threads(1)
FINS = [n for n in [f'fin_{k}_s{s}' for k in ('sup', 'es') for s in (1, 2, 3)] if os.path.exists(f'{lib.SHELF}/{n}.pt')]
NAMES = ['wave_invert_s2', 'wave_invert_s3', 'wave_body_avg_s2', 'relay_avg_s3', 'leg_s2', 'leg_s3', 'angle_s2', 'angle_s3'] + FINS
FIELD = [f'wave_body_field_s{s}@1x' for s in (1, 2, 3)]   # field wave chains baked at 1x (fieldpart.bake; log 2026-12-09 integration): the toy's default wave


def part(p): return {k: (v.reshape(-1).tolist() if v.dim() < 2 else v.tolist()) if k != 'A' else float(v.reshape(())) for k, v in p.items()}


def export():
    cells = {n: dict(slots=lib.meta(n)['port']['slots'], outs=lib.meta(n)['port']['out_slices']) for n in NAMES if lib.meta(n)['kind'] == 'cell'}
    scores = {n: lib.meta(n).get('scores') for n in FINS}
    import finschool as FS
    out = dict(consts=dict(CLOCK_N=7, PIECE=4, AMAX=C.AMAX), parts={**{n: part(lib.load(n)) for n in NAMES}, **{n: part(FS.get(n)) for n in FIELD}}, cells=cells, bugs={}, fins=FINS, fin_scores=scores,
               source='water/export_js.py: library/parts/*.pt (fin cells from water/finschool.py)')
    path = f'{HERE}/web/water_parts.json'; json.dump(out, open(path, 'w'), separators=(',', ':')); print('wrote', path, os.path.getsize(path), 'bytes')


@torch.no_grad()
def ref_swim(name, brain, body, T=600, seed=4242):
    rng = np.random.default_rng(seed); body.reset(th=float(rng.uniform(0, 2 * np.pi))); food = W.new_food(rng, W.NFOOD); rec = dict(name=name, wave=brain.spec['wave'], th0=body.th, food=food.tolist(), ticks=[])
    for t in range(T):
        nose = body.nose_world(); eye = VI.ring_eyes(nose, body.th, food, F.NEYE); b = brain.step(eye); b = b if isinstance(b, list) else [b]; body.step(b)
        rec['ticks'].append(dict(eye=eye.tolist(), bends=[np.asarray(x).tolist() for x in b], s0=float(brain.s0), pose=[body.x, body.y, body.th]))
    json.dump(rec, open(f'{HERE}/results/js_ref_{name}.json', 'w')); print('reference', name, 'pose', [round(v, 3) for v in rec['ticks'][-1]['pose']])


@torch.no_grad()
def ref_crab(i=1, T=600, seed=4243):
    br = CP.Brain(CR.spec(i)); rng = np.random.default_rng(seed); e = M.Millipede(CR.NS); e.reset(seed); e.th = float(rng.uniform(0, 2 * np.pi)); food = BG.new_food(rng, BG.NFOOD)
    rec = dict(name=f'crab{i}', spec=CR.spec(i), a0=e.a.tolist(), th0=e.th, food=food.tolist(), ticks=[])
    for t in range(T):
        c, _ = e.shape(); mid = e.to_world(c.mean(0)); eye = VI.ring_eyes(mid, e.th, food, 12); a, h = e.a.copy(), e.h.copy()
        act, s0 = br.step(eye, e.a, e.h, e.side, e.sg); e.step(act); sh, tips, rel = CR.claws(e, br.seer.m[0].numpy())
        rec['ticks'].append(dict(eye=eye.tolist(), a=a.tolist(), h=h.tolist(), act=np.asarray(act).tolist(), s0=float(s0), pos=e.pos.tolist(), th=float(e.th), tips=tips.tolist()))
    json.dump(rec, open(f'{HERE}/results/js_ref_crab{i}.json', 'w')); print('reference crab', i, 'pos', rec['ticks'][-1]['pos'])


if __name__ == '__main__':
    export()
    if FINS: ref_swim('fish_fin_avgwave', F.FishBrain(F.spec(2, FINS[-1])), W.fish())          # the old shelf wave chain (wave_body_avg_s2)
    os.environ['WAVE'] = 'wave_body_field_s{i}@1x'                                                   # the toy's default since log 2026-12-09 integration
    ref_swim('fish_hand', F.FishBrain(F.spec(1, 'hand')), W.fish())
    if FINS: ref_swim('fish_fin', F.FishBrain(F.spec(2, FINS[-1])), W.fish())
    ref_swim('octo_hand', O.OctoBrain(F.spec(3, 'hand')), O.body())
    ref_crab(1)
