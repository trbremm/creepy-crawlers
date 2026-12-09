"""Record biped runs for the toy page (docs/biped/runs.js). Every run is the Python board with the shelf adders (ADDER=part) unless said.
  STAND_GAINS=... WALK_GAINS=... python biped/export_js.py
Frame: 0 t, 1 comx, 2-3 torso top (x, z), 4-5 hip, 6-13 right knee/ankle/heel/toe, 14-21 left, 22 touchR, 23 touchL, 24 stance leg,
25 pitch, 26 forward speed, 27 placement law output (rad), [28-35 arms when the body has them], then slope felt (rad) and effort level E
at R.ie, R.ie + 1 (log 2026-12-09 effort).
Ramp runs: the world's gravity turns by the slope once the body passes x0 (biped/world.py); the page draws the floor bent at x0."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W, board as BD, brain as BR

EVERY = 10                                                                 # one frame per 10 ticks = 20 ms


def record(kind, gains, adder='part', seed=1, m=1.0, world=901, secs=10.0, push=None, speed=None, target=None, speedfn=None, ramp=None, load=0.0, effort=None):
    import effort_gains as EG, math
    w = W.World(world, slope=EG.Ramp(math.radians(ramp[1]), ramp[0]) if ramp else 0.0, load=load)
    if push: w.set_push(*push)
    import layers as LY
    Br = BR.Stand if kind == 'stand' else (LY.Layered if kind == 'layers' else BR.Walk)
    os.environ['M'] = str(m)
    b = Br(BD.make_adders(adder, Br.n, seed, m, np.random.default_rng(10_000 + world)), gains)
    if kind != 'stand':
        if effort is not None: b.effort = effort
        if speed is not None: b.speed = speed
        if target is not None: b.target = target
    F, cmdline, fell = [], [], None
    for i in range(int(secs / W.DT)):
        s = w.senses()
        if kind != 'stand' and speedfn: b.speed = speedfn(w.t)
        u = b(s)
        if i % EVERY == 0:
            top, hip, legs = w.pose(); tr = b.trace
            row = [round(w.t, 3), s['comx'], *top, *hip]
            for L in legs: row += [v for p in L for v in p]
            row += [*s['touch'], int(getattr(b, 'st', -1)), s['pitch'], s['comv'], tr.get('place', 0.0)]
            for A in getattr(w, 'arms_pose', []): row += [v for p in A for v in p]          # 28-35: right shoulder, hand, left shoulder, hand
            ie = len(row); row += [s['slope'], tr.get('E', 0.0)]                             # then slope felt, effort E (index ie, ie + 1)
            F.append([round(float(v), 3) for v in row])
            if kind != 'stand': cmdline.append(round(float(tr.get('cmd', b.speed)), 3))
        if not w.step(u): fell = round(w.t, 2); break
    return dict(F=F, dt=W.DT * EVERY, T=F[-1][0], fellAt=fell, cmdline=cmdline or None, push=list(push[:2]) if push else None, target=target,
                x0=-3, x1=max(12, (target or 0) + 3), ramp=[ramp[0], round(math.radians(ramp[1]), 5)] if ramp else None, load=load or None,
                effort=effort is not None, ie=ie, body=W.BODY)


def main():
    gs = json.load(open(os.environ.get('STAND_GAINS', f'{HERE}/results/gains_stand_s1.json')))['gains']
    gw = json.load(open(os.environ.get('WALK_GAINS', f'{HERE}/results/gains_walk_s1.json')))['gains']
    R = {}
    def add(key, label, desc, **kw): r = record(**kw); r.update(label=label, desc=desc); R[key] = r; print(key, 'T', r['T'], 'fell', r['fellAt'], 'x', r['F'][-1][1])
    add('stand', 'stand', 'Standing on shelf adders (seed 1, density 1). Ankles hold the centre of mass over the feet.', kind='stand', gains=gs, secs=6)
    add('pushf', 'push forward', 'A 150 N shove forward for 0.1 s at 2 s. The ankles take it.', kind='stand', gains=gs, secs=6, push=(2.0, 150.0, 0.1))
    add('pushb', 'push back (stand)', 'A 150 N shove backward. The ankle is at the heel, so standing feet cannot catch a backward fall.', kind='stand', gains=gs, secs=6, push=(2.0, -150.0, 0.1))
    add('stepb', 'push while walking', 'Walking at 0.6 m/s, a 100 N shove backward at 4 s: the next steps land shorter and it walks on (93% of pushed fresh worlds held, 1x-3x).', kind='walk', gains=gw, secs=10, push=(4.0, -100.0, 0.1), speed=0.6)
    add('walk', 'walk 0.8', 'Commanded 0.8 m/s: four shelf adders, and a hand rule only for when the legs swap. It walks slower than told (about 0.5 m/s).', kind='walk', gains=gw, secs=10, speed=0.8)
    add('speeds', 'slow, fast, stop', 'The speed command changes: 0.4, then 1.1, then 0 m/s. It speeds up and stops to step in place, but its top speed is about 0.6 m/s.', kind='walk', gains=gw, secs=12,
        speedfn=lambda t: 0.4 if t < 4 else (1.1 if t < 8 else 0.0))
    add('mark', 'walk to a mark', 'A mark 4 m ahead: commanded speed = 0.8 x distance to the mark, through a fifth adder. It slows and steps in place, here about 1 m past the mark (median miss on fresh worlds 0.4 m).', kind='walk', gains=gw, secs=12, target=4.0)
    os.environ.update(SWITCH='clock', CLOCK='delay', CLOCKSEED='3')
    add('legs', 'legs own clocks', 'Leg layer: no body-wide timer. Each leg times its own swing with a shelf relay chain (a travelling front, read like a ruler) and lands on touch; walking to the 4 m mark.', kind='walk', gains=gw, secs=12, target=4.0)
    os.environ['SWITCH'] = 'hand'
    add('dens3', 'density 3x', 'Every adder at 3x point density, nothing retrained: it walks as at 1x.', kind='walk', gains=gw, secs=10, speed=0.8, m=3.0)
    add('dens05', 'density ½x', 'Every adder at half density. Half density is the weak case of every 16-point shelf part (19-71% of fresh worlds still up).', kind='walk', gains=gw, secs=10, speed=0.8, m=0.5)
    os.environ['SUMPART'] = 'fsum_L1H3_s{seed}'                                                           # field adders (log 2026-12-09 integration)
    add('field05', 'field adders ½x', 'The same board at half density with field adders (each adder a field, resampled at any density): it walks (95-100% of fresh worlds up). At 1x these fall a little more than the old adders, so they are not the default yet.', kind='walk', gains=gw, secs=10, speed=0.8, m=0.5)
    del os.environ['SUMPART']
    effort_runs(add, gw)
    out = os.path.join(HERE, '..', 'docs', 'biped', 'runs.js')
    open(out, 'w').write('window.BIPED_RUNS=' + json.dumps(R, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


def effort_runs(add, gw):
    # effort layer (log 2026-12-09 effort): ramps from x = 1 m, the trained effort cell (field part) at 1x on shelf adders s1 at 1x
    import effort as EF, effort_cell as EC
    eg = json.load(open(os.environ.get('EFFORT_LAW', f'{HERE}/results/effort_law.json')))['gains']; ek = dict(EF.EFF, **eg)
    wg = dict(gw, **{k: eg[k] for k in ('KE_P', 'KE_A', 'KE_PD', 'KE_AD', 'KE_V')}); EP = os.environ.get('EPART', 'effort_lp94_s1'); EW = int(os.environ.get('EWORLD', '953'))
    cell = lambda: EC.PartEffort(ek, EP, 1.0, np.random.default_rng(7))
    add('rampnone', 'ramp 5°, no effort', 'A ramp of 5° from 1 m, asked 0.6 m/s, the old board: it reaches the foot of the ramp and marks time there.', kind='walk', gains=gw, secs=14, speed=0.6, ramp=(1.0, 5.0), world=EW)
    add('rampup', 'ramp 5°, effort', 'The same ramp with the effort layer: the trained effort cell low-passes the slope it feels and the speed it lacks; the board leans into the hill and steps shorter.', kind='walk', gains=wg, secs=14, speed=0.6, ramp=(1.0, 5.0), world=EW, effort=cell())
    add('rampload', 'ramp 5° + 8 kg', 'Up the 5° ramp with an 8 kg backpack (a third of the body): effort again.', kind='walk', gains=wg, secs=14, speed=0.6, ramp=(1.0, 5.0), load=8.0, world=EW, effort=cell())
    add('downnone', 'down 8°, no effort', 'Down an 8° ramp, the old board: it runs away (about twice the asked speed).', kind='walk', gains=gw, secs=12, speed=0.6, ramp=(1.0, -8.0), world=EW)
    add('down', 'down 8°, effort', 'Down the 8° ramp with the effort layer: effort goes negative, the board leans back and takes longer steps: a brake.', kind='walk', gains=wg, secs=12, speed=0.6, ramp=(1.0, -8.0), world=EW, effort=cell())


def effort_extra():
    """ONLY=effort: add the effort (ramp) scenarios to the existing runs.js. ECAL=probe WALK_GAINS=biped/results/gains_walk_s3_r2.json"""
    out = os.path.join(HERE, '..', 'docs', 'biped', 'runs.js'); txt = open(out).read()
    R = json.loads(txt[txt.index('=') + 1:txt.rindex(';')])
    gw = json.load(open(os.environ.get('WALK_GAINS', f'{HERE}/results/gains_walk_s1.json')))['gains']
    def add(key, label, desc, **kw): r = record(**kw); r.update(label=label, desc=desc); R[key] = r; print(key, 'T', r['T'], 'fell', r['fellAt'], 'x', r['F'][-1][1])
    effort_runs(add, gw)
    open(out, 'w').write('window.BIPED_RUNS=' + json.dumps(R, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


def layers_extra():
    """ONLY=layers: add the joint-layer scenarios to the existing runs.js (run once with ARMS=0, once with ARMS=1; ARMS is read at import)."""
    from world import ARMS
    out = os.path.join(HERE, '..', 'docs', 'biped', 'runs.js'); txt = open(out).read()
    R = json.loads(txt[txt.index('=') + 1:txt.rindex(';')])
    os.environ.update(CLOCK='delay', CLOCKSEED='3', JOINTS='shared')
    def add(key, label, desc, **kw): r = record(**kw); r.update(label=label, desc=desc); R[key] = r; print(key, 'T', r['T'], 'fell', r['fellAt'], 'x', r['F'][-1][1])
    if ARMS:
        ga = json.load(open(f'{HERE}/results/gains_layers_s1_arms2.json'))['gains']
        add('armsback', 'arms: shove back', 'Told to stand (command 0), a 150 N shove backward at 5 s. The arms swing to make up and it steps back and stays up (backward shoves on a standing biped: 43% of fresh worlds up with arms, 12% without, 3 seeds).', kind='layers', gains=ga, secs=10, push=(5.0, -150.0, 0.1), speed=0.0)
        g3 = json.load(open(f'{HERE}/results/gains_layers_s3_arms2.json'))['gains']
        add('armswalk', 'arms: walk 0.8', 'Layered board with arms (gains seed 3): the body layer sends target angles; one servo form drives every joint, shoulders included. Told 0.8 m/s it walks only about 0.3: the arm boards balance better but follow speed worse.', kind='layers', gains=g3, secs=10, speed=0.8)
    else:
        gl = json.load(open(f'{HERE}/results/gains_layers_s1_shared.json'))['gains']
        add('noarmsback', 'no arms: shove back', 'The same shove on the layered board without arms (its own school): it falls.', kind='layers', gains=gl, secs=10, push=(5.0, -150.0, 0.1), speed=0.0)
    open(out, 'w').write('window.BIPED_RUNS=' + json.dumps(R, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


def human_extra():
    """ONLY=human BODY=human: the human-proportioned body (log 2026-12-09 17:18), put first in runs.js. Run with ARMS=0, then ARMS=1."""
    from world import ARMS, BODY
    assert BODY == 'human'
    out = os.path.join(HERE, '..', 'docs', 'biped', 'runs.js'); txt = open(out).read()
    old = json.loads(txt[txt.index('=') + 1:txt.rindex(';')]); R = {k: v for k, v in old.items() if k.startswith('h_')}
    os.environ.update(CLOCK='delay', CLOCKSEED='3', JOINTS='shared')
    G = lambda f: json.load(open(f'{HERE}/results/{f}'))['gains']
    def add(key, label, desc, **kw): r = record(**kw); r.update(label=label, desc=desc); R[key] = r; print(key, 'T', r['T'], 'fell', r['fellAt'], 'x', r['F'][-1][1])
    if ARMS:
        add('h_arms', 'human, arms: walk 0.8', 'The human body with arms (gain seed 2), told 0.8 m/s. On this heavy-trunked body the arms add little: 90% of fresh runs up with arms against 95% without.', kind='layers', gains=G('gains_layers_s2_human_arms.json'), secs=10, speed=0.8)
    else:
        add('h_walk', 'human: walk 0.8', 'Human proportions (1.75 m, 70 kg, a heavy trunk on legs half the height). The layered board, re-schooled for this body, told 0.8 m/s: it walks about 0.8.', kind='layers', gains=G('gains_layers_s2_human.json'), secs=10, speed=0.8)
        add('h_speeds', 'human: slow, fast, stop', 'The speed command changes: 0.4, then 1.1, then 0 m/s (gain seed 3). A sudden stop from 1.1 is hard: in this world gain seeds 1 and 2 fall a second after it.', kind='layers', gains=G('gains_layers_s3_human.json'), secs=12, speedfn=lambda t: 0.4 if t < 4 else (1.1 if t < 8 else 0.0))
        add('h_mark', 'human: walk to a mark', 'A mark 4 m ahead (median miss on fresh worlds 0.10-0.60 m by gain seed).', kind='layers', gains=G('gains_layers_s3_human.json'), secs=12, target=4.0)
        add('h_back', 'human: shove back', 'Told to stand, a 150 N shove backward at 5 s. The robot body fell here 88% of the time; the human body stays up in 98% of fresh runs, without arms.', kind='layers', gains=G('gains_layers_s2_human.json'), secs=10, push=(5.0, -150.0, 0.1), speed=0.0)
        add('h_stand', 'human: stand, shove back', 'The standing board on the human body: a 150 N shove backward. The heel behind the ankle gives the foot a lever (100% held at 1x-3x; the robot body, heel at the ankle: 0%).', kind='stand', gains=G('gains_stand_s1_human.json'), secs=6, push=(2.0, -150.0, 0.1))
    R.update({k: v for k, v in old.items() if not k.startswith('h_')})
    open(out, 'w').write('window.BIPED_RUNS=' + json.dumps(R, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


def toy():
    """ONLY=toy BODY=human ARMS=1: the toy shows only the human body with arms (owner 12-09: "too much going on ... just keep the human
    with arms"). Writes runs.js from scratch: gain seed 3 (gains_layers_s3_human_arms), shelf adders s1 at 1x, leg clocks = relay chains."""
    from world import ARMS, BODY
    assert BODY == 'human' and ARMS
    os.environ.update(CLOCK='delay', CLOCKSEED='3', JOINTS='shared')
    g = json.load(open(f'{HERE}/results/gains_layers_s3_human_arms.json'))['gains']; R = {}
    def add(key, label, desc, **kw): r = record(kind='layers', gains=g, **kw); r.update(label=label, desc=desc); R[key] = r; print(key, 'T', r['T'], 'fell', r['fellAt'], 'x', r['F'][-1][1])
    add('walk', 'walk', 'Told to walk at 0.8 m/s.', secs=10, speed=0.8)
    add('speeds', 'slow, fast, stop', 'The speed command changes: 0.4, then 1.1, then 0 m/s.', secs=12, speedfn=lambda t: 0.4 if t < 4 else (1.1 if t < 8 else 0.0))
    add('mark', 'walk to a mark', 'It walks to a mark 4 m ahead and stops there.', secs=12, target=4.0)
    add('back', 'shove back', 'Standing still, a 150 N shove backward at 5 s. It steps back and stays up.', secs=10, push=(5.0, -150.0, 0.1), speed=0.0)
    add('fwd', 'shove forward', 'Standing still, a 150 N shove forward at 5 s. It steps forward and stays up.', secs=10, push=(5.0, 150.0, 0.1), speed=0.0)
    out = os.path.join(HERE, '..', 'docs', 'biped', 'runs.js')
    open(out, 'w').write('window.BIPED_RUNS=' + json.dumps(R, separators=(',', ':')) + ';\n'); print('wrote', out, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    {'toy': toy, 'human': human_extra, 'layers': layers_extra, 'effort': effort_extra}.get(os.environ.get('ONLY'), main)()
