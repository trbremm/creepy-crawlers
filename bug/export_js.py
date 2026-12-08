"""Export the bug's trained parts for the browser toy, and reference runs to check the JavaScript port against (thread "volume bug
in the toy", LOG 2026-12-08).
  python export_js.py          -> ../walk/web/vbug_parts.json (every part, as the frozen numbers Ribbon uses)
                                  results/js_ref_<bug>_ns<n>.json (per tick: eyes, leg angles and lifts, part outputs, body pose)
Parts: wave + clock = gait invert part (round 1, _l1n12) seeds 1-3, the port = gait body reference, cord relay seeds 1-3, leg seeds 1-3,
seek v2 (_dark) seeds 1-3. Nothing is trained here. The JS side (walk/web/vbug.js) rebuilds the link weights from these numbers exactly as
vol.weights does, so any body length works there too; walk/web/vbug_test.js replays the reference runs."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SUF', '_dark')
import bug as BG, vol as V, seek as SK, leg as LG
import milli as M, crawl as C
torch.set_num_threads(1)


def part(p): return {k: (v.reshape(-1).tolist() if v.dim() < 2 else v.tolist()) if k != 'A' else float(v.reshape(())) for k, v in p.items()}


def export():
    W2 = V.W2
    out = dict(consts=dict(K=V.K, REACH=W2.REACH, ALPHA=W2.ALPHA, BW=W2.BW, CENTRES=W2.CENTRES.tolist(), PW=BG.G.PW, RING=BG.RING,
                           LEG_NSLICE=LG.NSLICE, SEEK_NSLICE=SK.NSLICE, SEE=SK.SEE, EYES=SK.EYES.tolist(), AMAX=C.AMAX),
               port=part(BG.port_part()), wave={}, cord={}, leg={}, seek={},
               bugs=['2222', '3333', '3111'],
               source='bug/export_js.py from branch claude/bug-from-parts: wave = ribbon/runs/gait_invert_ported_s*_l1n12.pt, port = gait_body_ref_l1n12.pt, '
                      'cord = ribbon/runs/cord_relay_s*.pt, leg = bug/runs/leg_s*.pt, seek = bug/runs/seek_s*_dark.pt')
    for s in (1, 2, 3):
        out['wave'][s] = part(BG.wave_part(s)); out['cord'][s] = part(BG.cord_part(s)); out['leg'][s] = part(LG.load(s)); out['seek'][s] = part(SK.load(s))
    path = os.path.join(HERE, '..', 'walk', 'web', 'vbug_parts.json'); json.dump(out, open(path, 'w'), separators=(',', ':'))
    print('wrote', path, os.path.getsize(path), 'bytes')


@torch.no_grad()
def reference(bug='2222', ns=4, steps=3000, world_seed=100000):
    """bug.day, recorded tick by tick (same order of operations)"""
    b = BG.make(None, ns, mix=dict(zip(('wave', 'cord', 'leg', 'seek'), map(int, bug))))
    rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    food = BG.new_food(rng, BG.NFOOD); rec = dict(bug=bug, ns=ns, a0=e.a.tolist(), th0=float(e.th), food0=food.tolist(), new=[], ticks=[]); eaten = 0
    for t in range(steps):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); eye = SK.eyes(head, e.th, food)
        a, h = e.a.copy(), e.h.copy()
        act, s0 = b.step(eye, e.a, e.h, e.side, e.sg)
        e.step(act)
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any():
            eaten += int(hit.sum()); nf = BG.new_food(rng, int(hit.sum())); food[hit] = nf; rec['new'].append([t, np.where(hit)[0].tolist(), nf.tolist()])
        rec['ticks'].append(dict(eye=[float(x) for x in eye], a=a.tolist(), h=h.tolist(), act=np.asarray(act, float).tolist(), s0=float(s0),
                                 clock=float(b.c_out), pos=e.pos.tolist(), th=float(e.th)))
    rec['eaten'] = eaten; path = os.path.join(HERE, 'results', f'js_ref_{bug}_ns{ns}.json'); json.dump(rec, open(path, 'w'))
    print(f'reference bug {bug} ns {ns}: {steps} ticks, ate {eaten}; wrote {path}', flush=True)


if __name__ == '__main__':
    export()
    for bug, ns, steps in (('2222', 4, 3000), ('3333', 6, 1500), ('3111', 8, 1500)): reference(bug, ns, steps)
