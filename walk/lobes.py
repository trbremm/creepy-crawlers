"""The collection: every trained part that works, in one place (owner's question, LOG 2026-12-02 23:30).
  python lobes.py            print the catalogue and check that every file is there
  from lobes import load;  part = load('trail')      -> dict with theta (the trained numbers), and how to call it
A part belongs to one of three levels. They connect only through the commands named here, which is what lets them be swapped:
  MOTOR  a leg rule (one shared rule for every leg). Takes commands, moves joints.
  NAV    a brain. Takes senses, gives commands to a MOTOR part (or to the dot body that imitates one).
  LOBE   sits on top of a NAV brain and changes what it sees.
`evidence` says how many seeds learned it and whether it worked on legs unchanged; details are in LOG.md at the given entry.
Parts that did NOT work are listed at the bottom so nobody rebuilds them by accident."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)

SKILL_SENSES = "22 senses of skills.py: target 3, danger 3, antennae 5, scent 2, touch 3, ears 2, warmth 2, gravity 2"
P = []


def part(name, level, files, takes, gives, code, evidence, log, note=''):
    P.append(dict(name=name, level=level, files=files, takes=takes, gives=gives, code=code, evidence=evidence, log=log, note=note))


# ---- MOTOR: leg rules -------------------------------------------------------------------------------------------------
part('legs', 'MOTOR', [f'runs/target_legg_6_{s}.npz' for s in (1, 2, 3)], 'turn command in [-1, 1]', 'joint velocities for any even number of legs',
     'crawl_target.LegGain', '3 of 3 seeds steer (26-27 m of 40 in 6 s); work on 8 and 12 legs, not on 4', '2026-12-01 target sense',
     'the three "leg sets" every brain is tested on; leg set 1 follows changing commands best')
part('legs_selfcol', 'MOTOR', [f'runs/target_legg_6_{s}_sc.npz' for s in (1, 2, 3)], 'turn command', 'joint velocities; legs do not cross (run with SELFCOL=1)',
     'crawl_target.LegGain', '3 of 3 win back the speed lost to self collision (25.9-26.9 m)', '2026-12-02 21:10')
part('legs_reverse', 'MOTOR', ['runs/rev_legr2_6_1_ft_fr.npz'], 'turn command, drive in [-1, 1] (1 forward, -1 backward)', 'joint velocities',
     'crawl_reverse.LegRev2', '1 of 3 seeds: 30.7 m backward, 31.1 m forward, steers in reverse, works on 8 and 12 legs', '2026-12-02 20:30', 'drive 0 does not stop this one')
part('legs_stop', 'MOTOR', ['runs/rev_legr_6_2_ft.npz', 'runs/rev_legr_6_3_ft.npz'], 'turn command, drive in [0, 1] (1 walk, 0.5 half speed, 0 stand)', 'joint velocities',
     'crawl_reverse.LegRev', '3 of 3 stop; 2 of 3 (these) give half speed at half drive untrained; none reverses', '2026-12-02 13:10')
part('turn_by_sides', 'NAV+MOTOR', ['runs/pivot_1.npz', 'runs/pivot_2.npz'], 'direction of a goal (2 eyes)', 'left drive, right drive -> its own leg rule (trained together)',
     'pivot.lobe + crawl_reverse.LegRev3 (theta[:32] lobe, theta[32:] legs)', '2 of 3 seeds: faces a goal behind in 1.3 s (2.4 rad/s); seeking 21-23 m', '2026-12-02 23:10',
     'walks weakly once it faces the goal')
part('legs_spin', 'MOTOR', [f'runs/rev_legr3_6_{s}_ft_spin.npz' for s in (1, 2, 3)], 'turn command, drive per side (left, right) in [-1, 1]', 'joint velocities',
     'crawl_reverse.LegRev3', '3 of 3: (-1, +1) turns on the spot at 2.4-2.5 rad/s; forward steering 26.5-27.1 m and reverse 30-31 m kept; 12 legs too', '2026-12-03 04:45',
     'the most complete leg rule so far: steer, reverse, spin (no stop)')
part('face_and_go', 'NAV', [f'runs/pivot_{s}_frozen_on_spin.npz' for s in (1, 2, 3)], 'direction of a goal (2 eyes)', 'left drive, right drive -> legs_spin run 1 (frozen; theta[:32] lobe, theta[32:] legs)',
     'pivot.lobe + crawl_reverse.LegRev3', '3 of 3: faces a goal behind in 1.2-1.3 s, then walks: 24.4-25.4 m; 26-28 m on 8 and 12 legs', '2026-12-03 06:30')
part('feel_thump', 'NAV', [f'runs/vib_{s}_lag.npz' for s in (1, 2, 3)], '6 foot lags from the lag organ (run with VLAG=1), 6 ground flags, belly (recurrent)', 'turn command', 'vib.Brain',
     '3 of 3 walk to a thumper by the order in which the feet feel it (12-13.5 m; -8 to -11 without the order); legs 9 of 9', '2026-12-03 06:30', 'the lag organ is hand-built')
# ---- NAV: brains trained on the dot, plugged into `legs` unchanged ---------------------------------------------------------
part('navigate', 'NAV', [f'runs/brain_{s}.npz' for s in (1, 2, 3)], '2 target eyes, 3 antennae', 'turn command', 'brain.Brain',
     '3 of 3; touching obstacles 11% -> 1-2%; on legs 9 of 9 pairs', '2026-12-02 09:48', 'brain 3 is the careful one (used under the map lobe)')
for k, ev, lg in (('seek', '3 of 3 with the front-first schedule; 27 m; legs 9 of 9', '23:10'), ('listen', '3 of 3 with the front-first schedule; 23 m; legs 9 of 9', '23:10')):
    part(k, 'NAV', [f'runs/skill_{k}_{s}_cur.npz' for s in (1, 2, 3)], SKILL_SENSES, 'turn command, claw command', 'skills.Brain', ev, '2026-12-02 ' + lg)
for k, ev, lg in (('avoid', 'touching 17% -> 1%', '16:25'), ('flee', 'caught 13% -> 6-7% (easy task); never caught on legs', '16:25'), ('orbit', '18 m of arc round a target', '19:20'),
                  ('hug', '9-10 m along a wall', '19:20'), ('trail', '25-26 m of scent trail; leg sets 2, 3 lower (15-20)', '16:25'), ('warm', '11-13 m with one directionless sensor', '16:25'),
                  ('climb', '11 m of height with the gravity sense; uses claws', '14:20'), ('contour', '6-8 m of level arc on a steep flank', '16:25')):
    part(k, 'NAV', [f'runs/skill_{k}_{s}.npz' for s in (1, 2, 3)], SKILL_SENSES, 'turn command, claw command', 'skills.Brain', '3 of 3; legs 9 of 9; ' + ev, '2026-12-02 ' + lg)
part('forage', 'NAV', [f'runs/forage_{s}.npz' for s in (1, 2, 3)], '2 food eyes, 2 danger eyes, 3 antennae, hunger, fear (recurrent)', 'turn command', 'forage.RBrain',
     '3 of 3; 6-8.5 food per minute against 0.7 random; legs 9 of 9', '2026-12-02 13:10', 'eyes do the work; hunger is only a clock here')
part('forage_hungry', 'NAV', [f'runs/forage_{s}_drv.npz' for s in (1, 2, 3)], 'as forage (run with STARVE=10 SATED=0.7 PEN=15)', 'turn command', 'forage.RBrain',
     '3 of 3 use hunger as a drive (told "full" they starve twice as often); fear unused', '2026-12-02 16:36')
# ---- LOBE ---------------------------------------------------------------------------------------------------------------
part('route_habit', 'LOBE', [f'runs/maplobe_{s}.npz' for s in (1, 2, 3)], "navigate's senses, own position and heading, which target, touching (recurrent)",
     "an angle that shifts the target in navigate's eyes (use with brain_3)", 'maplobe.Lobe', '3 of 3 get round a pocket wall (60 of 60 worlds); legs 9 of 9. NOT a map: always goes left',
     '2026-12-02 15:00')

NOT_WORKING = [
    ('foot feeler, whisker, threat sense wired into the leg rule', 'not used (0 of 6, 0 of 3 against the control, 3-6 points)', 'senses belong in the brain'),
    ('bump (touch only)', '0 of 3', 'the body slides round obstacles, touch has nothing to add; needs pocket walls'),
    ('floor vibration through the feet (vib.py)', '0 of 6, spins on the spot', 'easy version queued'),
    ('reverse with 5 drive weights (legr)', '0 of 3 reverse', 'use legs_reverse (legr2)'),
    ('a real map (maplobe)', '0 of 3 remember the open side', 'long-wall version running'),
    ('fear as a drive (forage)', 'no consistent effect in 6 brains', 'predator not worth avoiding'),
]


def load(name, seed=0):
    """seed = index into the part's file list."""
    p = next(q for q in P if q['name'] == name); z = np.load(f"{HERE}/{p['files'][seed]}", allow_pickle=True); return dict(p, theta=z['theta'], file=p['files'][seed])


if __name__ == '__main__':
    miss = 0
    for lv in ('MOTOR', 'NAV+MOTOR', 'NAV', 'LOBE'):
        print(f'\n== {lv} ==')
        for p in P:
            if p['level'] != lv: continue
            ok = [os.path.exists(f"{HERE}/{f}") for f in p['files']]; miss += len(ok) - sum(ok)
            print(f"{p['name']:14s} {sum(ok)}/{len(ok)} files | takes: {p['takes']} | gives: {p['gives']}\n{'':14s} {p['evidence']}  [LOG {p['log']}] {p['note']}")
    print('\n== did not work ==')
    for a, b, c in NOT_WORKING: print(f'  {a}: {b}; {c}')
    print(f'\n{len(P)} parts, {sum(len(p["files"]) for p in P)} files, {miss} missing')
