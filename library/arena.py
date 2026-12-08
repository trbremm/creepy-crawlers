"""Food arena for bugs composed from the library (LOG 2026-12-08 10:34). Same arena as bug/bug.py (20 m disc, 10 food items, 60 s).
  STAGE=A NS=4 MIXES=8 WORLDS=10 python library/arena.py     -> library/results/arena_<stage>_ns<ns>.json
Stages say which modules come from the library (the rest are the pre-library bug parts, seed drawn per bug from {2, 3}):
  A: clock + wave     B: + cord     C: + seek     D: + legs (all library)     E: D + antenna (arena with logs, see antenna.py)
  hand: the hand-rule bug (bug/bug.py teacher, every part replaced by its rule), clock period PERIOD."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import compose as CP, lib
import bug as BG
torch.set_num_threads(1)
STAGE, NS, MIXES, WORLDS = os.environ.get('STAGE', 'A'), int(os.environ.get('NS', '4')), int(os.environ.get('MIXES', '8')), int(os.environ.get('WORLDS', '10'))
CLOCK_N = int(os.environ.get('CLOCK_N', '7')); PIECE = int(os.environ.get('PIECE', '4')); OUT = os.environ.get('OUT', '')
LOGS = int(os.environ.get('LOGS', '0')); FEEL = int(os.environ.get('FEEL', '1'))
os.makedirs(f'{HERE}/results', exist_ok=True)


def log_world(rng, n=6):
    """n fallen logs: rows of posts (r 0.3, 0.4 m apart), 3-7 m long, random direction, at 4-16 m from the centre (the bug starts at the centre)"""
    import world as WD
    posts = []
    for _ in range(n):
        c = rng.uniform(4, 16) * np.array([np.cos(a := rng.uniform(0, 2 * np.pi)), np.sin(a)]); d = rng.uniform(0, np.pi); L = rng.uniform(3, 7)
        for u in np.arange(-L / 2, L / 2 + 1e-9, 0.4): posts.append((c[0] + u * np.cos(d), c[1] + u * np.sin(d), 0.3))
    return WD.World(posts)


@torch.no_grad()
def day_logs(brain, ns, world_seed, feelers=True):
    """bug.py's day with logs; feelers (world.sense) go to the brain; stuck = share of 5 s windows in which the head moved < 0.3 m"""
    import milli as M, crawl as C, seek as SK
    rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi); wd = log_world(rng); e.world = wd
    food = BG.new_food(rng, BG.NFOOD); ok = np.ones(len(food), bool)
    def place(n):
        f = BG.new_food(rng, n)
        for i in range(n):
            while not wd.ground(f[i:i + 1])[0] or min(np.hypot(*(wd.posts[:, :2] - f[i]).T)) < 0.8: f[i] = BG.new_food(rng, 1)[0]
        return f
    food = place(BG.NFOOD); eaten = 0; steps = int(BG.SECS / C.DT); heads = []; touch = 0
    for t in range(steps):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); eye = SK.eyes(head, e.th, food); fl = wd.sense(head, e.th)
        act, s0 = brain.step(eye, e.a, e.h, e.side, e.sg, feel=tuple(fl) if feelers else None)
        *_, info = e.step(act); heads.append(head.copy()); touch += float(e.touch.any())
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = place(int(hit.sum()))
    H = np.array(heads); w = int(5 / C.DT); moves = [np.hypot(*(H[i + w] - H[i])) for i in range(0, len(H) - w, w)]
    return dict(eaten=eaten, dist=float(np.hypot(info['x'], info['y'])), stuck=float(np.mean(np.array(moves) < 0.3)), touching=touch / steps)


@torch.no_grad()
def day_v(brain, ns, world_seed):
    """bug.py's day, but the brain sees through the eye ring (vision.ring_eyes, N 12)"""
    import milli as M, crawl as C, vision as VI
    rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi)
    food = BG.new_food(rng, BG.NFOOD); eaten = 0
    for t in range(int(BG.SECS / C.DT)):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0]))
        act, s0 = brain.step(VI.ring_eyes(head, e.th, food, 12), e.a, e.h, e.side, e.sg); *_, info = e.step(act)
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = BG.new_food(rng, int(hit.sum()))
    return dict(eaten=eaten, dist=float(np.hypot(info['x'], info['y'])))


POOL = os.environ.get('POOL', '')        # POOL=avg: every library module drawn from the averaged retrains only (<job>_avg* and relay_dens_norm parts that meet their bar, else all of them; LOG 2026-12-08 16:11)


OLD_FOR = os.environ.get('OLD_FOR', '').split(',')   # with POOL=avg: these jobs still from the old parts (diagnosis)


def _shelf(kind, job):
    names = lib.shelf(kind, job)
    if POOL == 'avg' and job not in OLD_FOR:                         # ready averaged parts; if none of a job meets its bar, all its averaged parts (said in the log)
        av = [n for n in lib.shelf(kind, job, ready=False) if ('_avg' in n or 'dens_norm' in n)]
        return [n for n in av if lib.meta(n).get('ready')] or av
    if POOL in ('old', 'avg'): return [n for n in names if '_avg' not in n]
    return names


def pools(stage, rng):
    old = int(rng.choice([2, 3]))
    p = dict(clock=_shelf('chain', 'invert'), wave=_shelf('chain', 'invert'), seek=f'old:seek_s{old}_dark', cord=f'old:cord_relay_s{old}', legs=f'old:leg_s{old}')
    if stage in ('B', 'C', 'D', 'E'): p['cord'] = _shelf('chain', 'relay')
    if stage in ('C', 'D', 'E'): p['seek'] = _shelf('cell', 'seek')
    if stage in ('D', 'E', 'Dos'): p['legs'] = _shelf('cell', 'leg')
    if stage == 'Dos': p['cord'] = _shelf('chain', 'relay')                 # D with the old seek (diagnosis)
    if stage in ('VC', 'VD'):                                                   # vision parts (bearing + steer) replace eyes + seek
        p.update(cord=_shelf('chain', 'relay'), seek='-', bearing=_shelf('module', 'bearing'), steer=_shelf('module', 'steer'))
        if stage == 'VD': p['legs'] = _shelf('cell', 'leg')
    if stage in ('DT', 'VDT'):                                                  # all library, legs s2/s3 each through a twist join (angle part)
        p.update(cord=_shelf('chain', 'relay'), seek=_shelf('cell', 'seek'), legs=['leg_s2', 'leg_s3'], twist=_shelf('cell', 'angle'))
        if stage == 'VDT': p.update(seek='-', bearing=_shelf('module', 'bearing'), steer=_shelf('module', 'steer'))
    if stage == 'E': p['antenna'] = _shelf('cell', 'antenna')
    if stage == 'EC':                                                           # C + the antenna, v3 parts although none meets its bar (a labelled test)
        p.update(cord=_shelf('chain', 'relay'), seek=_shelf('cell', 'seek'), antenna=[n for n in _shelf('cell', 'antenna', ready=False) if '_v3_' in n])
    return p


def main():
    res = []; t0 = time.time()
    if STAGE == 'hand':
        os.environ['RING'] = str(int(os.environ.get('PERIOD', '16')) // 2); BG.RING = int(os.environ['RING'])
        for w in range(WORLDS):
            b = BG.make(1, NS, hand=('seek', 'cord', 'clock', 'wave', 'leg')); r = BG.day(b, NS, 100000 + w); res.append(dict(mix=-1, world=w, **r))
        print(f'hand ns {NS} period {2 * BG.RING}: food {np.mean([r["eaten"] for r in res]):.2f} ({WORLDS} worlds) {time.time() - t0:.0f}s', flush=True)
    else:
        for mx in range(MIXES):
            rng = np.random.default_rng(1000 * NS + mx); spec = CP.random_spec(NS, rng, pools(STAGE, rng), PIECE, CLOCK_N); e = []
            for w in range(WORLDS):
                r = day_logs(CP.Brain(spec), NS, 200000 + w, FEEL) if LOGS else (day_v if STAGE.startswith('V') else BG.day)(CP.Brain(spec), NS, 100000 + w); e.append(r['eaten']); res.append(dict(mix=mx, world=w, spec=spec, **r))
            print(f'stage {STAGE} ns {NS} mix {mx}: food {np.mean(e):.2f} sd {np.std(e):.2f} | clock {spec["clock"]["part"]} wave {[p for p, _ in spec["wave"]]} '
                  f'seek {spec.get("seer") or spec["seek"]} cord {spec["cord"] if isinstance(spec["cord"], str) else [p for p, _ in spec["cord"]]} legs {spec["legs"] if isinstance(spec["legs"], str) else sorted(set(spec["legs"]))} {time.time() - t0:.0f}s', flush=True)
        m = [np.mean([r['eaten'] for r in res if r['mix'] == k]) for k in range(MIXES)]
        print(f'stage {STAGE} ns {NS}: mixes median {np.median(m):.2f} min {np.min(m):.2f} max {np.max(m):.2f} ({MIXES} mixes x {WORLDS} worlds)', flush=True)
        if LOGS: print(f'stage {STAGE} ns {NS} logs: stuck share median {np.median([np.mean([r["stuck"] for r in res if r["mix"] == k]) for k in range(MIXES)]):.3f}', flush=True)
    fn = f'{HERE}/results/arena_{STAGE}{"_logs" if LOGS else ""}_ns{NS}{"_pool" + POOL if POOL else ""}{"_old" + "_".join(OLD_FOR) if OLD_FOR != [""] else ""}{OUT}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(res, open(fn, 'w'), indent=1)


if __name__ == '__main__':
    main()
