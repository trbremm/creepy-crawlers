"""Export the all-library bug with twisted legs (library/arena.py stage DT, LOG 2026-12-08 14:20) for the critters toy, and reference runs.
  python library/export_libbug.py   -> walk/web/libbug_parts.json (library clock/wave invert, relay, seek v3, legs s2/s3, angle s2/s3, antenna v3 parts)
                                       library/results/js_ref_lib_<bug>_ns<n>[_ant].json (bug.py's day, or the log arena with feelers, tick by tick)
Nothing is trained here. walk/web/libbug.js rebuilds the strips from these numbers as library/port.py and compose.py do.
Every part of these bugs is a library part on the field port: clock ring, wave chain, seek cell (two eyes), cord chain, one leg cell per
leg (left legs; right legs hear (wave, steer) through a half turn), and on every leg a twist join turned by an angle part's arrow.
A bug's legs list is used in turn along the body (leg i takes legs[i % len]), so the toy can add or remove segments."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib, compose as CP
import importlib.util as _iu
_sp = _iu.spec_from_file_location('libarena', os.path.join(HERE, 'arena.py')); AR = _iu.module_from_spec(_sp); _sp.loader.exec_module(AR)   # library/arena.py (bug/ has its own arena.py)
import bug as BG, milli as M, crawl as C, seek as SK
torch.set_num_threads(1)

L2, L3 = 'leg_s2', 'leg_s3'
# three arena mixes that ate well (library/results/arena_DT_ns*.json), with their own legs lists
BUGS_BEFORE_1212 = {'A': dict(clock='wave_invert_s2', wave=['wave_invert_s3'], seek='seek_v3_s3', cord=['relay_s3'], twist='angle_s3', legs=[L2] * 7 + [L3], src='arena_DT_ns4 mix 7: 14.4 food'),
        'B': dict(clock='wave_invert_s2', wave=['wave_invert_s2', 'wave_invert_s2'], seek='seek_v3_s2', cord=['relay_s3', 'relay_s1'], twist='angle_s3',
                  legs=[L2] * 4 + [L3] * 7 + [L2] * 3 + [L3] * 2, src='arena_DT_ns8 mix 6: 8.3 food'),
        'C': dict(clock='wave_invert_s3', wave=['wave_invert_s2'], seek='seek_v3_s3', cord=['relay_s2'], twist='angle_s2', legs=[L3, L2] * 3 + [L3, L3], src='arena_DT_ns4 mix 4: 13.7 food')}
# since log 2026-12-12 (thread "Direct the pending density fixes", library/bug_density.py): the cord relays and the twist angle are field parts
# baked at 1x (lib.load '<name>@1x'). In the body, 3 bugs x 10 fresh worlds: equal at 1x (14.0 / 12.1 / 9.4 vs 13.3 / 11.9 / 8.6 food) and they
# hold ½x-3x (A 12.5-13.9, C 9.9-11.5, B 8.6-10.2), where the old relay and angle lose up to half. relay_s2 -> frelay_L1H3_s3 (field s2 misses its bar).
_FIELD_1212 = {'relay_s1': 'frelay_L1H3_s1@1x', 'relay_s2': 'frelay_L1H3_s3@1x', 'relay_s3': 'frelay_L1H3_s3@1x', 'angle_s2': 'angle_field_s2@1x', 'angle_s3': 'angle_field_s3@1x'}
BUGS = {b: dict(d, cord=[_FIELD_1212[c] for c in d['cord']], twist=_FIELD_1212[d['twist']], src=d['src'] + '; cord + twist field parts since 2026-12-12')
        for b, d in BUGS_BEFORE_1212.items()}
ANTENNAE = ['antenna_v3_s1', 'antenna_v3_s2', 'antenna_v3_s3']
# scanning antennae (library/antscan.py, LOG 2026-12-09): a board of shelf parts per seed set: HOLD -> hand commit -> OVERRIDE
SCANS = {f'scan_s{k}': dict(hold=f'hold_d97_avg_s{k}', override=f'override_avg_s{k}', decay=0.97, scan=0.8, base=0.5, flen=1.5) for k in (1, 2, 3)}
CLOCK_N, PIECE = 7, 4
GEARS, GEAR_RULER = ['gear_avg_s1_r', 'gear_avg_s7_r'], 'relay_avg_s3'   # gear cells (library/reverse.py, log 2026-12-09): walk backwards out of tight spots
BENDCORD = 'relay_avg_s2'                       # bend piece of the bending board (library/bendsteer.py ARM=joint, LOG 2026-12-09)
BENDCELL, BENDRATE = 'follow_chain_avg_s3', 5   # since LOG 2026-12-09 09:08: the trained leaky follower cell replaces the relay piece (ARM=leaky)


def spec(b, ns, antenna=None):
    cuts = [PIECE] * (ns // PIECE) + ([ns % PIECE] if ns % PIECE else []); d = BUGS[b]
    return dict(segments=ns, clock=dict(part=d['clock'], n=CLOCK_N), wave=[[d['wave'][i % len(d['wave'])], n] for i, n in enumerate(cuts)], seek=d['seek'], antenna=antenna,
                cord=[[d['cord'][i % len(d['cord'])], n] for i, n in enumerate(cuts)], legs=[d['legs'][i % len(d['legs'])] for i in range(2 * ns)], twist=d['twist'])


# mixes the evolution arena can make (docs/arena): the eye ring instead of the two-eyed seek part, old legs, no twist
MIXES = {'VDT': dict(clock='wave_invert_s3', wave=['wave_invert_s2'], seer=dict(bearing='bearing_s3', steer='steer_s1', N=12), cord=['relay_s2'], twist='angle_s2', legs=[L3, L2]),
         'Cold': dict(clock='wave_invert_s2', wave=['wave_invert_s3'], seek='seek_v3_s1', cord=['relay_s1'], twist=None, legs='old:2'),
         'Dlib': dict(clock='wave_invert_s2', wave=['wave_invert_s2'], seek='seek_v3_s2', cord=['relay_s3'], twist=None, legs=[L3])}


def spec_of(d, ns):
    cuts = [PIECE] * (ns // PIECE) + ([ns % PIECE] if ns % PIECE else [])
    sp = dict(segments=ns, clock=dict(part=d['clock'], n=CLOCK_N), wave=[[d['wave'][i % len(d['wave'])], n] for i, n in enumerate(cuts)], seek=d.get('seek', '-'), antenna=None,
              cord=[[d['cord'][i % len(d['cord'])], n] for i, n in enumerate(cuts)],
              legs=f"old:leg_s{d['legs'][4:]}" if isinstance(d['legs'], str) else [d['legs'][i % len(d['legs'])] for i in range(2 * ns)])
    if d.get('twist'): sp['twist'] = d['twist']
    if d.get('seer'): sp['seer'] = d['seer']
    return sp


@torch.no_grad()
def reference_mix(name, ns, steps, world_seed=100001):
    import vision as VI
    d = MIXES[name]; sp = spec_of(d, ns); br = CP.Brain(sp); rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    food = BG.new_food(rng, BG.NFOOD); rec = dict(bug=name, jsspec=d, ns=ns, spec=sp, a0=e.a.tolist(), th0=float(e.th), food0=food.tolist(), new=[], ticks=[]); eaten = 0
    for t in range(steps):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); eye = VI.ring_eyes(head, e.th, food, 12) if d.get('seer') else SK.eyes(head, e.th, food); a, h = e.a.copy(), e.h.copy()
        act, s0 = br.step(eye, e.a, e.h, e.side, e.sg); e.step(act)
        dd = np.hypot(*(food - head).T); hit = dd < BG.EAT
        if hit.any(): eaten += int(hit.sum()); nf = BG.new_food(rng, int(hit.sum())); food[hit] = nf; rec['new'].append([t, np.where(hit)[0].tolist(), nf.tolist()])
        rec['ticks'].append(dict(eye=[float(x) for x in eye], feel=None, a=a.tolist(), h=h.tolist(), act=np.asarray(act, float).tolist(), s0=float(s0), pos=e.pos.tolist(), th=float(e.th)))
    rec['eaten'] = eaten; path = os.path.join(HERE, 'results', f'js_ref_lib_mix_{name}_ns{ns}.json'); json.dump(rec, open(path, 'w'))
    print(f'reference mix {name} ns {ns}: {steps} ticks, ate {eaten}; wrote {path}', flush=True)


def part(p): return {k: (v.reshape(-1).tolist() if v.dim() < 2 else v.tolist()) if k != 'A' else float(v.reshape(())) for k, v in p.items()}


def export():
    names = sorted({n for d in list(BUGS.values()) + list(BUGS_BEFORE_1212.values()) for n in [d['clock'], d['seek'], d['twist']] + d['wave'] + d['cord'] + d['legs']} | set(ANTENNAE))   # bugs_before: the toy's Build: before (thread "Retrofit the critters bug as reference")
    names = sorted(set(names) | {n for d in SCANS.values() for n in (d['hold'], d['override'])})
    names = sorted(set(names) | {n for d in MIXES.values() for n in ([d['clock'], d.get('seek'), d.get('twist')] + d['wave'] + d['cord'] + ([] if isinstance(d['legs'], str) else d['legs'])) if n})
    cells = {n: dict(slots=lib.meta(n)['port']['slots'], outs=lib.meta(n)['port']['out_slices']) for n in names if lib.meta(n)['kind'] == 'cell'}
    names = sorted(set(names) | {BENDCORD, BENDCELL})
    names = sorted(set(names) | {'bit_ring_b4_s2'})
    names = sorted(set(names) | set(GEARS) | {GEAR_RULER})                  # the gear cells and the ruler's relay part (library/reverse.py; libbug.js Gear)                         # the place memory's ring bit (memory/bitschool.py; libbug.js MemMap)                        # the bend piece (library/bendsteer.py, turning by bending)
    for g in GEARS: cells[g] = dict(slots=lib.meta(g)['port']['slots'], outs=lib.meta(g)['port']['out_slices'])
    cells[BENDCELL] = dict(slots=lib.meta(BENDCELL)['port']['slots'], outs=lib.meta(BENDCELL)['port']['out_slices'])
    out = dict(gears=GEARS, consts=dict(GEAR_RULER=GEAR_RULER, RULER_PIECES=12, VNORM=2.0, CLOCK_N=CLOCK_N, PIECE=PIECE, AMAX=C.AMAX, BENDCORD=BENDCORD, BENDCELL=BENDCELL, BENDRATE=BENDRATE, SEG=M.SEG, BMAX=M.BMAX, VB=M.VB, DT=C.DT), parts={n: part(lib.load(n)) for n in names}, cells=cells, bugs=BUGS, bugs_before=BUGS_BEFORE_1212, antennae=ANTENNAE, scans=SCANS,
               source='library/export_libbug.py: library/parts/*.pt; antenna v3 parts are labelled not ready on the shelf (none meets its bar)')
    path = os.path.join(HERE, '..', 'walk', 'web', 'libbug_parts.json'); json.dump(out, open(path, 'w'), separators=(',', ':')); print('wrote', path, os.path.getsize(path), 'bytes')


@torch.no_grad()
def reference(b, ns, steps, antenna=None, world_seed=100000):
    """bug.py's day (or, with an antenna, arena.day_logs with feelers), recorded tick by tick"""
    sp = spec(b, ns, antenna); br = CP.Brain(sp); rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    if antenna: wd = AR.log_world(rng); e.world = wd
    food = BG.new_food(rng, BG.NFOOD)
    if antenna:
        def place(n):
            f = BG.new_food(rng, n)
            for i in range(n):
                while not wd.ground(f[i:i + 1])[0] or min(np.hypot(*(wd.posts[:, :2] - f[i]).T)) < 0.8: f[i] = BG.new_food(rng, 1)[0]
            return f
        food = place(BG.NFOOD)
    rec = dict(bug=b, ns=ns, spec=sp, a0=e.a.tolist(), th0=float(e.th), food0=food.tolist(), new=[], ticks=[], posts=wd.posts.tolist() if antenna else None); eaten = 0
    for t in range(steps):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); eye = SK.eyes(head, e.th, food); a, h = e.a.copy(), e.h.copy()
        fl = tuple(float(x) for x in wd.sense(head, e.th)) if antenna else None
        act, s0 = br.step(eye, e.a, e.h, e.side, e.sg, feel=fl); e.step(act)
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any():
            eaten += int(hit.sum()); nf = place(int(hit.sum())) if antenna else BG.new_food(rng, int(hit.sum())); food[hit] = nf; rec['new'].append([t, np.where(hit)[0].tolist(), nf.tolist()])
        rec['ticks'].append(dict(eye=[float(x) for x in eye], feel=fl, a=a.tolist(), h=h.tolist(), act=np.asarray(act, float).tolist(), s0=float(s0), pos=e.pos.tolist(), th=float(e.th)))
    rec['eaten'] = eaten; path = os.path.join(HERE, 'results', f'js_ref_lib_{b}_ns{ns}{"_ant" if antenna else ""}.json'); json.dump(rec, open(path, 'w'))
    print(f'reference library bug {b} ns {ns}{" antenna " + antenna if antenna else ""}: {steps} ticks, ate {eaten}; wrote {path}', flush=True)


@torch.no_grad()
def reference_scan(k=1, world_seed=300002, steps=3000):
    """the scanning antenna board alone, tick by tick, inside a wood-pile day (inputs: seek steer, feeler arrows; output: steer)"""
    import antscan as AS
    AS.REC = 1; os.environ['DECAY'] = '0.97'; d = SCANS[f'scan_s{k}']; sp = spec('A', 4)
    r = AS.day_wood(CP.Brain(sp), 4, world_seed, f"board:hand:{d['override']}:hold={d['hold']}")
    rec = dict(scan=f'scan_s{k}', ticks=[dict(s=float(a), ar=np.asarray(b, float).tolist(), out=float(c)) for a, b, c in r['rec'][:steps]], eaten=r['eaten'])
    path = os.path.join(HERE, 'results', f'js_ref_scan_s{k}.json'); json.dump(rec, open(path, 'w')); print('wrote', path, 'touch ticks', sum(1 for t in rec['ticks'] if np.abs(t['ar']).sum() > 0))


if __name__ == '__main__':
    export()
    if '--scan' in sys.argv:
        for k in (1, 2, 3): reference_scan(k)
        sys.exit()
    if '--mixes' not in sys.argv:
        for b, ns, steps, ant in (('A', 4, 3000, None), ('B', 8, 3000, None), ('C', 6, 1500, None), ('A', 4, 3000, 'antenna_v3_s3')): reference(b, ns, steps, ant)
    for name, ns in (('VDT', 4), ('Cold', 5), ('Dlib', 6)): reference_mix(name, ns, 1500)
