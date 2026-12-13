## 2026-12-13 06:56 — Practice falls cut the sense short: let the toddler get up and practise on


Follows LOG 2026-12-13 05:25 (seed 2's misses are its left-foot sense).

**Why the left-foot sense was biased.** `practice()` ended at the first fall. Re-running each stage's practice (`/tmp/pf.py`, same seeds 8000+10s+k, each seed's toddler gains as the scaffold): seeds 1 and 3 practise the full 240 T at every size. Seed 2 falls at 98 T (g .25), 100 T (.75) and **34 T (adult)**. At the adult size, cycle 0 lifts the right leg (stands on the left) from 15 T; the fall at 34 T ends practice with little left-foot one-sole data and no later cycles. Re-practising the adult step from the .75 map (`/tmp/repr.py`): seed 8024 at 240 or 480 T gives the identical map (same fall), left bias dy -.047 L, right lift 0/8; seed 9124: bias -.004, 8/8; seed 9024: bias -.004 but still 0/8. So the fall explains the big bias. A small bias is not enough by itself: 9024 still fails. Something else in that map matters.

**Change.** `practice(..., get_up=True)`: after a fall the toddler gets up (fresh body in the stance pose, same sense, new scaffold state) and practises on until T_total; falls are recorded. `growth_live.py --getup` uses it and stores `practice_falls`. Default unchanged.

**Run.** `python biped/growth_live.py --parts --getup --seed S --gens 6 --out biped/results/growth_live_getup_sS.json`, S = 1, 2, 3 (no --keep: it chose the new set 11 of 12 times).

**Prediction.** Seeds 1 and 3 do not fall in practice, so their results match `growth_live_keep` within ES noise. Seed 2 recovers >= 14/16 on its own senses at .5 and adult, and the right lift recovers at every size. **Would change my mind:** seed 2 still misses the right lift after a full practice, which would mean the left-foot map is wrong for a reason other than missing data (as practice seed 9024 hints).

**Results.** The container restarted twice (07:13 and about 07:39 UTC) and killed the three-seed growth runs both times. The first run reached half size. Its partial output is in `biped/results/growth_live_getup_s*_partial.txt`.
- Seed 1: 16 / 16 / 15 at sizes 0 / .25 / .5. Seed 2: 16 / 8 / 8. Seed 3: 0 / 0 / 1, as before.
- So seed 2 still misses 8 of 16 at quarter and half size with get-up practice. **Prediction failed** at .5.

Targeted tests on seed 2 at adult size. Each starts from its .75 map, uses practice seed 8024, then tests the right lift on worlds 900000-900007 (`/tmp/repr.py`, `/tmp/falls.py`, `/tmp/gate.py`):

| practice | falls | left-foot bias dy, dx (L) | right lift |
|---|---|---|---|
| ends at first fall (as before) | 1 | -.047, -.010 | 0/8 |
| gets up, practises on | 3 (34, 43, 97 T) | -.050, +.003 | 0/8 |
| gets up, learns only while pelvis tilt < 10 deg | 3 | -.023, -.011 | 0/8 |
| gets up, learns only while pelvis tilt < 5.7 deg | 3 | -.015, -.009 | **8/8** |
| practice seed 9024 (no falls), tilt < 10 deg | 0 | -.004, -.006 | 0/8 |

- **Missing practice was not the cause.** Practising on after the fall leaves the bias unchanged.
- **Learning while tipping poisons the map.** While the body tips, sole pressure no longer marks where the weight is. Pausing learning while the pelvis is tilted by more than about 6 degrees cuts the bias to a third and fixes the right lift (8/8).
- **This is a lead from one practice seed.** Practice seed 9024 learns a map with almost no bias, yet the right lift still fails (0/8). So a small RMS bias during the lift is not sufficient.
- **Next:** gate learning on tilt (a felt cue, the head's or pelvis's tilt) in `practice()`. Then rerun growth on 3 seeds when the container can hold a 70-minute run. Then find what else breaks seed 2's right lift with the 9024 map.
