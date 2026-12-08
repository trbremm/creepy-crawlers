"""Export the seeing bug (stage VC of library/arena.py, LOG 2026-12-08 13:14) for the browser toy, and reference runs to check the JS against.
  python library/export_js.py    -> walk/web/seebug_parts.json (library clock/wave invert and relay parts s1-3 on the field port, the vision
                                    thread's bearing (mirror-paired ring) and steer s1-3; the old legs come from vbug_parts.json)
                                    library/results/js_ref_seer_<name>_ns<n>.json (bug.py's day seen through the eye ring, tick by tick)
Nothing is trained here. The JS (walk/web/seebug.js) rebuilds the strips and ribbons from these numbers as library/port.py and bug/vol.py do."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib, port as PT, compose as CP, vision as VI
import bug as BG, milli as M, crawl as C
torch.set_num_threads(1)

# the toy's three seeing bugs: arena mixes that ate well (library/results/arena_VC_ns*.json); chain pieces of 4 slices, parts used in turn
BUGS = {'A': dict(clock='wave_invert_s3', wave=['wave_invert_s2'], cord=['relay_s2'], bearing='bearing_s3', steer='steer_s1', legs=3, src='arena_VC_ns4 mix 4: 15.0 food'),
        'B': dict(clock='wave_invert_s2', wave=['wave_invert_s2', 'wave_invert_s3'], cord=['relay_s1'], bearing='bearing_s1', steer='steer_s1', legs=2, src='arena_VC_ns8 mix 2: 13.2 food'),
        'C': dict(clock='wave_invert_s2', wave=['wave_invert_s2'], cord=['relay_s1', 'relay_s3'], bearing='bearing_s3', steer='steer_s2', legs=2, src='arena_VC_ns8 mix 0: 10.9 food')}
CLOCK_N, PIECE, N_EYE = 7, 4, 12


def spec(b, ns):
    cuts = [PIECE] * (ns // PIECE) + ([ns % PIECE] if ns % PIECE else []); d = BUGS[b]
    return dict(segments=ns, clock=dict(part=d['clock'], n=CLOCK_N), wave=[[d['wave'][i % len(d['wave'])], n] for i, n in enumerate(cuts)], seek='-', antenna=None,
                seer=dict(bearing=d['bearing'], steer=d['steer'], N=N_EYE), cord=[[d['cord'][i % len(d['cord'])], n] for i, n in enumerate(cuts)], legs=f"old:leg_s{d['legs']}")


def part(p): return {k: (v.reshape(-1).tolist() if v.dim() < 2 else v.tolist()) if k != 'A' else float(v.reshape(())) for k, v in p.items()}


def export():
    names = [f'wave_invert_s{s}' for s in (1, 2, 3)] + [f'relay_s{s}' for s in (1, 2, 3)] + [f'bearing_s{s}' for s in (1, 2, 3)] + [f'steer_s{s}' for s in (1, 2, 3)]
    out = dict(consts=dict(CLOCK_N=CLOCK_N, PIECE=PIECE, N_EYE=N_EYE, SEE=VI.SEE, FIELD_R=0.6, FIELD_Z=0.5), parts={n: part(lib.load(n)) for n in names},
               bugs=BUGS, source='library/export_js.py: library/parts/*.pt (branch claude/part-library); bearing and steer shelved from the vision thread (PR 36)')
    path = os.path.join(HERE, '..', 'walk', 'web', 'seebug_parts.json'); json.dump(out, open(path, 'w'), separators=(',', ':')); print('wrote', path, os.path.getsize(path), 'bytes')


@torch.no_grad()
def reference(b, ns, steps, world_seed=100000):
    """arena.day_v, recorded tick by tick"""
    br = CP.Brain(spec(b, ns)); rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    food = BG.new_food(rng, BG.NFOOD); rec = dict(bug=b, ns=ns, spec=spec(b, ns), a0=e.a.tolist(), th0=float(e.th), food0=food.tolist(), new=[], ticks=[]); eaten = 0
    for t in range(steps):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); eye = VI.ring_eyes(head, e.th, food, N_EYE); a, h = e.a.copy(), e.h.copy()
        act, s0 = br.step(eye, e.a, e.h, e.side, e.sg); e.step(act)
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any(): eaten += int(hit.sum()); nf = BG.new_food(rng, int(hit.sum())); food[hit] = nf; rec['new'].append([t, np.where(hit)[0].tolist(), nf.tolist()])
        rec['ticks'].append(dict(eye=[float(x) for x in eye], a=a.tolist(), h=h.tolist(), act=np.asarray(act, float).tolist(), s0=float(s0), clock=float(br.c_prev[0, 0]),
                                 pos=e.pos.tolist(), th=float(e.th)))
    rec['eaten'] = eaten; path = os.path.join(HERE, 'results', f'js_ref_seer_{b}_ns{ns}.json'); json.dump(rec, open(path, 'w'))
    print(f'reference seeing bug {b} ns {ns}: {steps} ticks, ate {eaten}; wrote {path}', flush=True)


if __name__ == '__main__':
    export()
    for b, ns, steps in (('A', 4, 3000), ('B', 8, 3000), ('C', 6, 1500)): reference(b, ns, steps)
