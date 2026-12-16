"""Deliberate checks of the dent laws against the shipped worker. See the 21:21 prediction entry.

python frankenbolt-dents/tests.py silence|lines|resistance|fixed|capacity
"""
import json, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from sim import worker, samples, birth, heading, gap          # noqa: E402
from theory import board, Seams, contrast, write_map, fam, rho_box   # noqa: E402

BIRTHS = (0, 500, 999)
AXES = (0, 45, 90, 135)


def V(deg, speed=.05):
    a = math.radians(deg)
    return [round(speed*math.cos(a), 14), round(-speed*math.sin(a), 14)]


def dent(call, B, i, deg, core, quiet=200):
    st = call(B, birth(B, i), samples(0, 20), core=core)['state']
    return call(B, st, samples(20, 40, V(deg))+samples(60, quiet), core=core)['state']


def save(name, obj):
    (HERE/name).write_text(json.dumps(obj, indent=1, allow_nan=False), encoding='utf8')


def silence(kinds=('seams', 'resistance'), name='silence.json'):
    """Predictions 1 and 2: ten minutes of silence after every dent."""
    out = []
    for kind in kinds:
        core = 'seams' if kind == 'seams' else 'resistance'
        B = board(kind)
        with worker() as call:
            for i in BIRTHS:
                for deg in [a+o for a in AXES for o in (0, 180)]:
                    st = dent(call, B, i, deg, core)
                    s0 = st['seams']['sign']
                    r = call(B, st, samples(260, 6000), core=core, trace=True)
                    rows = r['rows']
                    flips = sum(a != b for a, b in zip(s0, r['state']['seams']['sign']))
                    late = np.array([x['load'] for x in rows[3000:]])
                    res = np.array([x['resistance'] for x in rows]) if core == 'resistance' else None
                    out.append(dict(core=kind, birth=i, dent=deg, set=sum(x < 0 for x in s0), flips_in_10_min=flips,
                                    max_abs_load_last_5_min=float(abs(late).max()),
                                    min_resistance=None if res is None else float(res.min()),
                                    heading_start=heading(rows[0]), heading_end=heading(rows[-1])))
                    print(out[-1], flush=True)
    save(name, out)


def lines():
    """Prediction 3: same-line experience never resets; crossing experience does."""
    B = board('seams'); S = Seams(B); M = contrast(S)
    out = []
    with worker() as call:
        for i in BIRTHS:
            for deg in AXES:
                st = dent(call, B, i, deg, 'seams')
                s0 = np.array(st['seams']['sign'], float)
                for off in range(0, 360, 15):
                    r = call(B, st, samples(260, 600, V(deg+off)), core='seams')
                    s = np.array(r['state']['seams']['sign'], float)
                    sp, _ = write_map(S, np.array(V(deg+off)), sign=s0, M=M)
                    out.append(dict(birth=i, dent=deg, offset=off, set=int((s0 < 0).sum()),
                                    resets=int(((s0 < 0) & (s > 0)).sum()), new=int(((s0 > 0) & (s < 0)).sum()),
                                    theory_resets=int(((s0 < 0) & (sp > 0)).sum()),
                                    theory_new=int(((s0 > 0) & (sp < 0)).sum()), agree=int((s == sp).sum())))
                print(i, deg, [(o['offset'], o['resets'], o['theory_resets']) for o in out[-24:]], flush=True)
    save('lines.json', out)


def resistance(kind='resistance', name='resistance.json'):
    """Prediction 4: in the resistance genome a reverse exposure resets only seams whose
    steady reset contrast reaches the fatigue floor."""
    B = board(kind); S = Seams(B); M = contrast(S)
    th, lo, Tf, Tr = S.theta, B['resistance']['low'], B['resistance']['fatigue_s'], B['resistance']['recovery_s']
    b = th*Tf/Tr-lo; Lc = (-b+math.sqrt(b*b+4*th*th*Tf/Tr))/2
    out = []
    with worker() as call:
        for i in BIRTHS:
            for deg in [a+o for a in AXES for o in (0, 180)]:
                st = dent(call, B, i, deg, 'resistance')
                s0 = np.array(st['seams']['sign'], float)
                for secs in (4, 30):
                    r = call(B, st, samples(260, secs*10, V(deg+180))+samples(260+secs*10, 200), core='resistance')
                    s = np.array(r['state']['seams']['sign'], float)
                    # theory: steady reset contrast of each set seam under the reverse motion
                    c = (s0*(M@fam(S, s0, np.array(V(deg+180)))))
                    reset = (s0 < 0) & (s > 0)
                    out.append(dict(birth=i, dent=deg, seconds=secs, set=int((s0 < 0).sum()), resets=int(reset.sum()),
                                    contrast_of_reset=sorted(float(x) for x in c[reset]),
                                    set_above_Lc=int(((s0 < 0) & (c >= Lc)).sum()),
                                    set_below_floor_reset=int((reset & (c < lo)).sum())))
                    print(out[-1], flush=True)
    save(name, dict(L_c=Lc, low=lo, rows=out))


def fixed():
    """Prediction 5: fixed seams forget with the familiarity, time constant 3 s."""
    B = board('seams')
    out = []
    with worker() as call:
        for i in BIRTHS:
            for deg in AXES:
                h = []
                for d in (deg, deg+180):
                    st = call(B, birth(B, i), samples(0, 20), core='fixed')['state']
                    r = call(B, st, samples(20, 40, V(d))+samples(60, 600), core='fixed', trace=True)
                    h.append(([heading(x) for x in r['rows'][40:]],
                              [float(np.mean(x['familiar'])) for x in r['rows'][40:]]))
                g = [gap(a, b) for a, b in zip(h[0][0], h[1][0])]
                out.append(dict(birth=i, dent=deg, gap=g, familiar=h[0][1]))
                t = np.arange(len(g))/10
                print(i, deg, [round(g[k], 3) for k in (1, 10, 30, 100, 200, 400, 599)], flush=True)
    save('fixed.json', out)


def capacity():
    """Prediction 6: how many distinct dents single exposures write, and how many the motor reads."""
    B = board('seams'); S = Seams(B); M = contrast(S)
    out = []
    with worker() as call:
        for i in BIRTHS[:1]:
            for deg in range(360):
                st = dent(call, B, i, deg, 'seams', quiet=20)
                s = st['seams']['sign']
                fresh = birth(B, 0); fresh['bend'] = [0.]*len(s)
                fresh['seams'] = dict(sign=s, load=[0.]*len(s), count=0)
                tr = call(B, fresh, samples(0, 20), core='seams', freeze=True, rings=True)['rows'][-1]
                sp, _ = write_map(S, np.array(V(deg)), M=M)
                out.append(dict(dir=deg, reversed=[k for k, x in enumerate(s) if x < 0],
                                theory=[int(k) for k in np.where(sp < 0)[0]], transplant=heading(tr), speed=tr['speed']))
    maps = {tuple(o['reversed']) for o in out}; th = {tuple(o['theory']) for o in out}
    heads = {round(o['transplant']) for o in out}
    union = set().union(*maps)
    print('distinct maps', len(maps), 'theory maps', len(th), 'distinct rounded headings', len(heads), 'writable seams', len(union))
    save('capacity.json', dict(rows=out, distinct_maps=len(maps), theory_maps=len(th),
                               distinct_headings=len(heads), writable=sorted(union)))



def sequence():
    """Capacity, part two: a life of eight random pushes. Which past pushes can still be read?"""
    B = board('seams')
    single = {r['dir']: set(r['reversed']) for r in json.loads((HERE/'capacity.json').read_text())['rows']}
    out = []
    with worker() as call:
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            dirs = [int(x) for x in rng.integers(0, 360, 8)]
            st = call(B, birth(B, 0), samples(0, 20), core='seams')['state']
            t = 20; life = []
            for n, d in enumerate(dirs):
                st = call(B, st, samples(t, 40, V(d))+samples(t+40, 200), core='seams')['state']; t += 240
                s = st['seams']['sign']; now = {k for k, x in enumerate(s) if x < 0}
                fresh = birth(B, 0); fresh['bend'] = [0.]*len(s)
                fresh['seams'] = dict(sign=s, load=[0.]*len(s), count=0)
                h = heading(call(B, fresh, samples(0, 20), core='seams', freeze=True, rings=True)['rows'][-1])
                # best single-push explanation of the current map, and of the motor heading
                best = min(single, key=lambda k: len(single[k] ^ now))
                life.append(dict(push=d, set=len(now), heading=h,
                                 kept=[round(len(single[p] & now)/len(single[p]), 3) for p in dirs[:n+1]],
                                 nearest_single_map=best, opposite_of_heading=round((h+180) % 360)))
            out.append(dict(seed=seed, pushes=dirs, life=life))
            for x in life: print(seed, x, flush=True)
    save('sequence.json', out)


def safe():
    """The floor derived from the dent formula (log 2026-12-16 21:45): silence and reversal."""
    silence(('safe',), 'safe-silence.json')
    resistance('safe', 'safe-resistance.json')


if __name__ == '__main__':
    globals()[sys.argv[1]]()
