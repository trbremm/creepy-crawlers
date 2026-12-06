"""Super bug, step 3: navigation memory in a slowly changing world (owner, 2026-12-06: "maybe we can focus on navigation memory with a slow
changing world").   python placemem.py   -> results/placemem.json
Nothing is trained here. The frozen learning rule (59 numbers, one rule on every Kenyon-cell synapse) is pointed at PLACES instead of smells.
World (dot body, DAY (600) s, radius 45 m): 3 food patches (radius 5 m), 4 items each; an eaten item grows back in its patch after REGROW
(25) s, so a patch empties and the bug must go round between patches; every MOVE (150) s one patch moves to a new spot (the slow change).
The bug is near-sighted: it sees food only within SIGHT (6 m); then the frozen seek brain takes it there. Otherwise it wanders (a new random
turn command every second) unless its memory says otherwise. Outside the arena every bug turns back to the centre.
Place code (GIVEN, not learned: the bug is told where it is; our "way home" unit cannot do this yet): 20 plane waves over the ground with
random directions, phases and wavelengths 15-60 m (a grid-like, moire code), sent through the same fixed Kenyon layer as the smells
(200 cells, the 20 most active fire). Nearby places share Kenyon cells, so a memory spreads a few metres.
Memory: a lesson at the place where food is eaten (dopamine +1). Every ENC (2) s one encounter passes (the rule's memories fade as in the
schools). Steering by memory: the bug reads its memory at three imagined places 5 m ahead (left 50 deg, straight, right 50 deg; with plane
waves an imagined step is only a phase shift) and turns to the best, if any is above 0.1.
Bugs:
  none        no memory: wander + sight
  map_slow    one map, the live-trained rule (forgets 1% per encounter)             mb3_one_<s>
  map_fast    one map, the reversal-practice rule (forgets 13% per encounter)        mb_rule_rev_<s>
  map_hand    one map, hand rule (weight += activity x dopamine; never forgets)
  two         TWO memories: the slow map ("food grows here") minus a fast one ("I just found this place empty"), taught +1 whenever the
              bug stands where its map says food (> 0.3) and sees none. Long- and short-term memory as two chambers.
  one_pm      ONE slow map taught both ways: +1 at food, -1 when it stands where the map says food and sees none
  oracle      knows every patch and its items: walks to the nearest patch that has food
N (60) worlds, the same for every bug; rule seeds 1-3 for map_slow, map_fast, two, one_pm.
Scores: food per day; in each quarter of the day; 'stale': share of the day spent within 8 m of a spot a patch has LEFT (while it holds no patch)."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
os.environ['CPU'] = '1'
import creature as C, skills as S
from brain import CMD, YAW, SPD, TAU
import bugsmell as Bm
E = os.environ.get
DT, RW = C.DT, C.RW
DAY, REGROW, MOVE, SIGHT, ENC, NP, PR, NI_ = float(E('DAY', '600')), float(E('REGROW', '25')), float(E('MOVE', '150')), 6.0, 2.0, 3, 5.0, 4
_g = np.random.default_rng(4242); _a = _g.uniform(0, 2 * np.pi, 20); _k = (2 * np.pi / _g.uniform(15, 60, 20))[:, None] * np.stack([np.cos(_a), np.sin(_a)], 1); _ph = _g.uniform(0, 2 * np.pi, 20)


HOLD, ARSR, DRIFT = float(E('HOLD', '35')), float(E('ARSR', '8')), float(E('DRIFT', '0'))   # ars: stay within ARSR m of the last meal for HOLD s; DRIFT: reckoning error in m per 100 m walked
FA = (0.0, 0.785, -0.785, 1.571, -1.571, 2.356, -2.356, 3.1416)


def place(pos): return Bm.kenyon(np.sqrt(2) * np.cos(_k @ pos + _ph))


_unit = {}
def unit(kind):
    """NORM=1: the remembered value right after one lesson on an empty memory; values are divided by it, so one lesson = 1 (the thresholds 0.1 / 0.3 were written for that scale)."""
    if not E('NORM'): return 1.0
    if kind not in _unit: m = Bm.Memory(kind); k = place(np.zeros(2)); m.learn(k, 1.0); _unit[kind] = m.value(k)
    return _unit[kind]


def centre(rng, others):
    for _ in range(1000):
        a, d = rng.uniform(0, 2 * np.pi), rng.uniform(0, 1) ** 0.5 * (RW - 8); p = d * np.array([np.cos(a), np.sin(a)])
        if all(np.hypot(*(p - o)) > 18 for o in others): return p
    return p


def in_patch(rng, c): a, d = rng.uniform(0, 2 * np.pi), rng.uniform(0, 1) ** 0.5 * PR; return c + d * np.array([np.cos(a), np.sin(a)])


def run(brain, seed, bug, rs=1):
    rng = np.random.default_rng(int(seed) + 99); b, thb = brain; pos, th, c, ur = np.zeros(2), rng.uniform(0, 2 * np.pi), 0.0, 0.0
    cen = []
    for _ in range(NP): cen.append(centre(rng, cen + [np.zeros(2)]))
    cen = np.array(cen); food = np.array([[in_patch(rng, cen[p]) for _ in range(NI_)] for p in range(NP)]); back = np.zeros((NP, NI_))   # back: time at which an eaten item is there again
    slow = Bm.Memory({'map_slow': f'mb3_one_{rs}', 'two': f'mb3_one_{rs}', 'one_pm': f'mb3_one_{rs}', 'map_fast': f'mb_rule_rev_{rs}', 'map_hand': 'hand'}.get(bug, 'hand'))
    if E('FORGET') and hasattr(slow, 'keep'): slow.keep = 1 - float(E('FORGET'))                 # FORGET: override the rule's forgetting per encounter (a dial)
    us, uf = unit(slow.kind), unit(f'mb_rule_rev_{rs}'); sval = lambda k: slow.value(k) / us
    fast = Bm.Memory(f'mb_rule_rev_{rs}'); mem = bug not in ('none', 'oracle', 'ars'); left = []                                                    # left: spots a patch has moved away from
    value = (lambda k: sval(k) - fast.value(k) / uf) if bug == 'two' else sval
    pmeal, tmeal, off, rd = np.zeros(2), -1e9, np.zeros(2), np.random.default_rng(int(seed) + 5)      # last meal (for 'ars'); off: error of the bug's reckoned position (DRIFT)
    lastnear, gap, wasnear, returns = np.full(NP, -1.0), np.zeros(NP), np.zeros(NP, bool), 0          # for 'returns': meals at a patch the bug had been away from (> 10 m) for over 60 s
    steps = int(DAY / DT); eaten = np.zeros(4, int); stale = 0; nd = 0; nfol = 0; ndec = 0; ate = False; nmove = MOVE; follow = 0
    for t in range(steps):
        now = t * DT
        if now >= nmove:
            p = int(rng.integers(NP)); left.append(cen[p].copy()); cen[p] = centre(rng, [cen[q] for q in range(NP) if q != p] + left[-1:]); food[p] = [in_patch(rng, cen[p]) for _ in range(NI_)]; back[p] = now; nmove += MOVE; lastnear[p] = -1.0; gap[p] = 0.0; wasnear[p] = False
        there = back <= now; d = np.where(there, np.hypot(food[..., 0] - pos[0], food[..., 1] - pos[1]), np.inf); seen = d.min() < SIGHT; out = np.hypot(*pos) > RW
        if t % int(ENC / DT) == 0 and mem:
            k0 = place(pos + off); slow.tick(); fast.tick()
            if not seen and not ate and sval(k0) > 0.3:                                    # disappointment: the map says food, none is seen
                nd += 1
                if bug == 'two': fast.learn(k0, 1.0)
                elif bug == 'one_pm': slow.learn(k0, -1.0)
            ate = False
        x = np.zeros(S.NI)
        if out: x[0:3] = S.look(pos, th, np.zeros(2)); u = b.act(thb, x)[0]
        elif seen: x[0:3] = S.look(pos, th, food.reshape(-1, 2)[int(d.argmin())]); u = b.act(thb, x)[0]
        elif bug == 'oracle':
            has = there.any(1); dc = np.hypot(cen[:, 0] - pos[0], cen[:, 1] - pos[1]); p = int(np.where(has, dc, np.inf).argmin()) if has.any() else int(dc.argmin())
            x[0:3] = S.look(pos, th, cen[p]); u = b.act(thb, x)[0]
        elif bug == 'ars' and now - tmeal < HOLD and np.hypot(*(pos - pmeal)) > ARSR: x[0:3] = S.look(pos, th, pmeal); u = b.act(thb, x)[0]   # area-restricted search: stay near the last meal
        else:
            if t % 50 == 0:
                ur = float(rng.uniform(-0.6, 0.6)); follow = 0
                ndec += 1
                if mem:
                    if E('FAR'):                                                                 # far look: imagine places in 8 directions x 4 distances; a far place counts less (x exp(-dist / 30))
                        v = [(value(place(pos + off + r * np.array([np.cos(th + a), np.sin(th + a)]))) * np.exp(-r / 30), a) for a in FA for r in (5.0, 10.0, 20.0, 35.0)]; vb, ab = max(v)
                        if vb > 0.1: ur = 0.0 if abs(ab) < 0.3 else 0.6 * np.sign(ab); follow = 1; nfol += 1
                    else:
                        v = [value(place(pos + off + 5.0 * np.array([np.cos(th + a), np.sin(th + a)]))) for a in (0.87, 0.0, -0.87)]
                        if max(v) > 0.1: ur = (0.6, 0.0, -0.6)[int(np.argmax(v))]; follow = 1; nfol += 1
            u = ur
        c += (u - c) * DT / TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, CMD, YAW) * DT; pos = pos + np.interp(ac, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        if DRIFT: off = off + rd.normal(0, DRIFT * np.sqrt(np.interp(ac, CMD, SPD) * DT / 100), 2)
        nearnow = np.hypot(cen[:, 0] - pos[0], cen[:, 1] - pos[1]) < 10
        for p in np.where(nearnow)[0]:
            if not wasnear[p]: gap[p] = now - lastnear[p] if lastnear[p] >= 0 else 0.0
            lastnear[p] = now
        wasnear = nearnow
        d = np.where(there, np.hypot(food[..., 0] - pos[0], food[..., 1] - pos[1]), np.inf); j = np.unravel_index(int(d.argmin()), d.shape)
        if d[j] < 1.5:
            eaten[min(3, int(4 * now / DAY))] += 1; ate = True; back[j] = now + REGROW; p = j[0]; food[j] = in_patch(rng, cen[p])
            if mem: slow.learn(place(pos + off), 1.0)
            pmeal, tmeal = pos.copy(), now; returns += gap[p] > 60
        if left and min(np.hypot(*(pos - q)) for q in left) < 8 and np.hypot(cen[:, 0] - pos[0], cen[:, 1] - pos[1]).min() > 13: stale += 1
    return dict(food=int(eaten.sum()), quarters=eaten.tolist(), stale=stale / steps, returns=int(returns), disappointed=nd, followed=nfol / max(ndec, 1))


def main():
    NW = int(E('NW', '60')); brain = C.load(1)['seek']; seeds = range(700_000, 700_000 + NW); t0 = time.time(); out = {}
    conds = [('none', 'none', 1), ('oracle', 'oracle', 1), ('map_hand', 'map_hand', 1), ('ars', 'ars', 1)] + [(f'{b}_{s}', b, s) for b in ('map_slow', 'map_fast', 'two', 'one_pm') for s in (1, 2, 3)]
    if E('ONLY'): conds = [c for c in conds if c[0] in E('ONLY').split(',')]
    for name, bug, rs in conds:
        r = [run(brain, s, bug, rs) for s in seeds]; f = np.array([q['food'] for q in r])
        out[name] = dict(food=float(f.mean()), sem=float(f.std() / np.sqrt(NW)), quarters=np.mean([q['quarters'] for q in r], 0).round(2).tolist(), stale=float(np.mean([q['stale'] for q in r])), returns=float(np.mean([q['returns'] for q in r])), disappointed=float(np.mean([q['disappointed'] for q in r])), followed=float(np.mean([q['followed'] for q in r])), per_world=f.tolist(), n=NW)
        q = out[name]; print(f"{name:12s} food {q['food']:6.1f} +-{q['sem']:.1f}  by quarter {' '.join(f'{x:5.1f}' for x in q['quarters'])}  at left spots {q['stale']:5.1%}  return meals {q['returns']:4.1f}  {time.time() - t0:5.0f}s", flush=True)
    json.dump(dict(config=dict(day=DAY, regrow=REGROW, move=MOVE, sight=SIGHT, enc=ENC, patches=NP, items=NI_, worlds=NW, norm=bool(E('NORM')), far=bool(E('FAR')), forget=E('FORGET'), hold=HOLD, arsr=ARSR, drift=DRIFT), results=out), open(f'{HERE}/results/placemem' + E('TAG', '') + '.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
