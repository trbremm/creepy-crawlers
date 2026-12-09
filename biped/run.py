"""Run biped episodes.  python biped/run.py stand|walk  (env ADDER=hand|exact|part SEED M SECS PUSH=force_N PUSHT=s)"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W, board as BD, brain as BR


def episode(kind='stand', adder='hand', seed=1, m=1.0, world_seed=0, secs=10.0, push=None, g=None, record=0, speed=None, target=None, slope=0.0, load=0.0, effort=None):
    """push = (t0, force N, duration s); speed = command (m/s) or a function of time; target = x to walk to (school 3).
    Returns metrics and (if record) a pose every `record` ticks."""
    w = W.World(world_seed, slope=slope, load=load)
    if push: w.set_push(*push)
    import layers as LY
    Br = BR.Stand if kind == 'stand' else (LY.Layered if kind == 'layers' else BR.Walk)
    os.environ['M'] = str(m)                                                  # the leg layer's clocks run at the same point density as the adders
    A = BD.make_adders(adder, Br.n, seed, m, np.random.default_rng(10_000 + world_seed))
    b = Br(A, g)
    if effort is not None and kind == 'walk': b.effort = effort                 # effort layer (biped/effort.py), None = the old board
    n = int(secs / W.DT); frames = []; x0 = w.senses()['comx']; vs = []; cs = []; tq = 0.0
    for i in range(n):
        s = w.senses()
        if kind != 'stand':
            if callable(speed): b.speed = speed(w.t)
            elif speed is not None: b.speed = speed
            if target is not None: b.target = target
        u = b(s); tq += float((u ** 2).sum()) * W.DT
        ok = w.step(u); vs.append(s['comv']); cs.append(float(b.trace.get('cmd', 0.0)) if kind != 'stand' else 0.0)
        if record and i % record == 0:
            top, hip, legs = w.pose(); frames.append(dict(t=round(w.t, 3), top=top.round(3).tolist(), hip=hip.round(3).tolist(),
                                                          legs=[[p.round(3).tolist() for p in L] for L in legs], touch=s['touch'].tolist(),
                                                          st=int(getattr(b, 'st', -1)), comx=round(s['comx'], 3), sl=round(s['slope'], 4),
                                                          E=round(float(b.trace.get('E', 0.0)), 3) if kind == 'walk' else 0.0))
        if not ok: break
    s = w.senses(); T = (i + 1) * W.DT
    steps = getattr(b, 'steps', [])
    # speed tracking: the body speed averaged over 0.5 s against the command, after the first 1.5 s
    k = int(0.5 / W.DT); vv = np.convolve(vs, np.ones(k) / k, 'valid') if len(vs) > k else np.array([0.0]); cc = np.array(cs[k - 1:]) if len(vs) > k else np.array([0.0])
    s0 = int(1.5 / W.DT); track = float(np.mean(np.abs(vv[s0:] - cc[s0:]))) if len(vv) > s0 + 10 else 1.0
    r = dict(kind=kind, adder=adder, seed=seed, m=m, world=world_seed, up_s=round(T, 3), fell=bool(w.fallen), dist=round(s['comx'] - x0, 3),
             speed=round(float(np.mean(vs[len(vs) // 2:])) if vs else 0.0, 3), effort=round(tq / T, 4), nsteps=len(steps),
             step_t=round(float(np.mean([t for t, _ in steps[2:]])) if len(steps) > 3 else 0.0, 3),
             track=round(track, 3), alt=round(float(np.mean([steps[i][1] != steps[i - 1][1] for i in range(1, len(steps))])) if len(steps) > 1 else 0.0, 3))
    return r, frames


if __name__ == '__main__':
    kind = sys.argv[1] if len(sys.argv) > 1 else 'stand'
    P = float(os.environ.get('PUSH', '0')); push = (float(os.environ.get('PUSHT', '2')), P, 0.1) if P else None
    t0 = time.time()
    r, _ = episode(kind, os.environ.get('ADDER', 'hand'), int(os.environ.get('SEED', '1')), float(os.environ.get('M', '1')),
                   int(os.environ.get('WORLD', '0')), float(os.environ.get('SECS', '10')), push)
    print(json.dumps(r), f'{time.time() - t0:.1f}s')
