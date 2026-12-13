## 2026-12-13 08:45 — Tilt-gated practice: the sense learns only while the body is nearly upright


Follows LOG 2026-12-13 06:56. Coordinator 07:45: go ahead with the rerun (person asleep, standing autonomy rule).

**Change.**
- `practice(..., learn_tilt=deg)`: the sense learns only while the pelvis tilts less than `deg`.
- `growth_live.py --tilt_deg`: passes that limit to practice.
- Restart-safe checkpoint `<out>.ckpt.json`: one row per finished size. A relaunch with the same arguments resumes at the next size. The container restarted twice this morning; each size takes 10-17 minutes.

**Run.** `python biped/growth_live.py --parts --getup --tilt_deg 5.7 --seed S --gens 6 --out biped/results/growth_live_tilt_sS.json`, with S = 1, 2, 3.

**Prediction.**
- Seed 2 recovers at least 14/16 on its own senses at .5 and at adult size, and the right lift recovers at every size from .25.
- Seeds 1 and 3 stay within +-2 of `growth_live_keep`.
- **Would change my mind:** seed 2 still misses the right lift at .5 or adult. That would mean the gate fixed one practice seed by luck, as practice seed 9024 hints (small bias, still 0/8).

**Results.**
- Run: 3 seeds, own senses /16 and shelf adders summed over ½x-3x /64, on test worlds 900000-900007 x 2 sides.
- The relaunch after the 08:07 restart resumed from scratch (no checkpoint yet). This time it was held in the foreground turn, about 72 min.
- `biped/results/growth_live_tilt_s*.json`, compared with `growth_live_keep_s*` (practice without the gate):

| seed | .25 | .5 | .75 | adult | practice falls |
|---|---|---|---|---|---|
| 1 tilt | 16 / 45 | 14 / 59 | 16 / 63 | 16 / 62 | none |
| 1 before | 16 / 64 | 15 / 63 | 16 / 64 | 16 / 63 | |
| 2 tilt | **14 / 62** | **16 / 63** | 16 / 62 | **9 / 50** | .25: 1, .75: 1, adult: 3 |
| 2 before | 8 / 32 | 8 / 32 | 16 / 61 | 8 / 31 | |
| 3 tilt | 0 / 33 | 1 / 49 | 16 / 53 | 16 / 57 | none |
| 3 before | identical | | | | |

Seed 2 per side (`/tmp/sides.py`), recovered of 8:

| lift | .25 | .5 | .75 | adult |
|---|---|---|---|---|
| left | 6 | 8 | 8 | **1** |
| right | 8 | 8 | 8 | 8 |

**Against the prediction.**
- Partly held. Seed 2's right lift now recovers at every size. Seed 2 reaches 14/16 at .25 and 16/16 at .5.
- The adult misses the bar: 9/16 instead of >= 14. Its failures moved to the other foot: the left lift now gives 1/8.
- Seed 3 is identical to the earlier run, so the gate changed nothing there.
- Seed 1 is the same on its own senses, but at .25 it lost 19 of 64 recoveries on the adders. That is an ES path difference: the practice changed slightly and the school followed another path.

**Reading.** Pausing learning while the body tips removes the bias it caused. The adult seed 2 practice still falls 3 times, and those falls are now one-foot data for the other side. Its gains were schooled for 6 generations on a sense that changes size by size. Lead, 3 seeds. The fix is not complete for the adult.

**Next.**
- Repeat the side and bias test on the adult's new map (`/tmp/bias.py` for the right foot).
- Check whether the adult practice can avoid its falls: the scaffold gains at adult size, or a gentler first lift.
