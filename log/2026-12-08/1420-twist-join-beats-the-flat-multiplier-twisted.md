## 2026-12-08 14:20 — Twist join beats the flat multiplier; twisted-leg bug; antenna in a log arena


Follows LOG 13:20 (multiplier design). Owner in the thread: "We used topology to help with addition, did you consider that?" That led to the
**twist join** (`library/port.py` turn with a control arrow): a field slice turned by the angle of another arrow. On a dip-code arrow (a, 0)
turned by a unit arrow at angle φ, x = a cos φ, so the product is made by a turn. The half turn (seam) is the twist by π. A small trained
**angle** part makes the control arrow from the steer: [F(s, 0), P, P], output the whole arrow of slice 1, target (cos, sin) of arccos g with
g = 1 − 1.5 max(0, s), one tick late (`JOB=angle python library/school.py`, 2,000 steps).
Files: `library/results/school_mult_s*.json`, `school_angle_s*.json`, `legmult.json`, `arena_DT_ns*.json`, `arena_VDT_ns*.json`, `arena_C_logs_ns*.json`, `arena_EC_logs_ns*.json`.

**Flat multiplier cell (3 seeds, 3,000 steps). M1 failed.** RMSE against a·b one tick late: 0.36 / 0.38 / 0.102; where |a|, |b| > 0.8:
0.89 / 0.94 / 0.28 (M2 held: the corners are worst). 0 of 3 meet the bar of 0.10.

**Angle part (3 seeds).** Gain error (cos of the output angle against g): 0.63 / **0.050 / 0.046**. 2 of 3 ready.

**Leg + product, turn test** (4 segments, period 16, steer ±0.5; ratio to the teacher's heading change; straight walk ratio):

| Leg | alone | exact product | flat mult s1 / s2 / s3 | twist, exact angle | twist, angle s1 / s2 / s3 |
|---|---|---|---|---|---|
| s2 | 0.37 / 1.01 | 1.11 / 1.01 | 0.02 / 0.00 / 0.83 (walk 0.01 / 0.00 / 0.80) | 1.11 / 1.01 | 0.34 / **1.11 / 1.12** (walk 0.83 / 1.01 / 1.01) |
| s3 | 0.88 / 1.07 | 1.05 / 1.07 | 0.02 / 0.00 / 0.83 | 1.05 / 1.07 | 0.78 / **1.05 / 1.06** |

**M3 held** with the twist (s2: 0.37 → 1.11, walking kept), and with flat multiplier s3 only at the edge (0.83 / 0.80). Two flat
multipliers stop the leg altogether. With either ready angle part the twist matches the exact product to two decimals. The learned piece only maps one number to an angle; the product is made by geometry.

**Bugs with twisted legs** (all library: clock, wave, cord, seek v3, legs s2/s3 each draw, twist with angle s2/s3; 8 mixes × 10 worlds):

| Bug | 4 seg | 8 | 12 | 16 |
|---|---|---|---|---|
| D (legs s3 only, no twist; LOG 12:41) | 7.1 | 5.0 | 3.15 | 1.8 |
| **DT (twisted legs)** | **13.6** (12.8–14.4) | **7.95** | 3.35 | 2.0 |
| hand rules | 13.8 | 7.1 | 4.6 | 3.0 |
| seeing bug, twisted legs (VDT) | 10.05 | 4.9 | | |
| seeing bug, old legs (VC, LOG 13:14) | 13.45 | 10.8 | | |

- At 4 and 8 segments the all-library bug now matches the hand rules and the old bug: 13.6 against 13.8 and 12.9–15.0; 7.95 against 7.1 and 8.2–9.5.
  At 12 and 16 it is still below the hand rules.
- **Odd:** the seeing bug does worse with library legs than with old legs (10.05 against 13.45 at 4; 4.9 against 10.8 at 8). Not explained yet. A guess: the steer part's
  output is larger or jumpier than seek's, and the twist turns a large steer into a reversed stroke (g < 0 when s > 0.67).

**Antenna in a log arena** (6 logs of posts per world, feelers from world.sense; bugs = C configuration, library everything but old legs;
same 10 worlds for both arms; stuck = share of 5 s windows in which the head moved < 0.3 m). Antenna v3 parts, **none of which meets its bar**:

| | 4 seg: stuck / touching / food | 8 seg: stuck / touching / food |
|---|---|---|
| no antenna | 0.144 / 0.165 / 10.0 | 0.005 / 0.074 / 5.7 |
| antenna (v3 s1–s3) | **0.061** / 0.021 / 10.5 | 0.000 / 0.039 / 6.1 |

- By antenna seed at 4 segments: stuck 0.123 (s1), 0.050 (s2), 0.036 (s3) against 0.144. **L7 held**: 3 of 3 lower, 2 clearly.
- 8-segment bugs hardly get stuck even without antennae. Most of the stuck time at 4 segments comes from 3 of 10 worlds.

**Next.** Why the seeing bug loses with library legs (clip or scale the steer before the twist?); the angle part learned only the leg's
gain rule, so a general "number → angle" part would make the twist a general multiplier; antenna bar (corners) vs its arena use.
