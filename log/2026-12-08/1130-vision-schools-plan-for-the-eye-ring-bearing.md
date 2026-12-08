## 2026-12-08 11:30 — Vision schools: plan for the eye ring (bearing, motion, edges, looming) and predictions for bearing


**Ask (owner, 12-08, via the project chat):** "start with vision schools, abstracting to very basic skills that can combine"; "write a plan
for all of those". Plan: [`vision/PLAN.md`](../../vision/PLAN.md) (four schools: bearing, motion, edges, looming; how they combine through
ports into seeking, fleeing, wall-following and the optomotor reflex). This thread starts bearing and motion, then plugs bearing into the bug.

**Design (code: `vision/eye.py`, `vision/bearing.py`).**
- Eye ring: N ommatidia, one shared `leg.Part` slice (16 points, 1 input, 1 read-out) per ommatidium, the ribbon closed into a ring.
- Output: the field-port arrow over the eye, `m = (2/N) sum o_i (cos phi_i, sin phi_i)`. Teacher per slice `o_i = s cos(phi_i - theta*)`,
  the port's own pattern, so the arrow is exact at any N.
- Bearing scenes: 0-3 drifting blobs, brightest wins (runner-up <= 0.7 of it), new scene every 15-40 ticks, 6-tick settle window
  unscored. Train at N = 12, 3,000 steps, batch 32, 80 ticks, seeds 1-3. Tests: one scene held 60 ticks, scored on ticks 30-59, N = 6-32.

**Baseline (no school): the raw brightness dipole** (`python vision/bearing.py test`, row `raw`), 64 scenes per cell:
- one blob: median error 2-4 deg at every N (within 15 deg: 0.94-0.98), but arrow length 0.17-0.27 instead of about 1;
- two blobs: median error 10-17 deg, within 15 deg only 0.44-0.67 (it averages the two);
- dark: 0.01-0.02.
So pointing at a single blob needs no school; what the school must add is **choosing one blob** and a **clean arrow of standard length**.

**Predictions (before running).**
- B1: 3 of 3 seeds learn: at N = 12, one blob, median error < 5 deg and length / s within 0.8-1.2.
- B2: two blobs at N = 12: within 15 deg >= 0.8 in at least 2 of 3 seeds (raw: 0.55).
- B3: at other N the direction for one blob holds (< 5 deg, by symmetry), but the **length drifts** (a local rule makes a bump of fixed
  width in slices, so the arrow shrinks on big eyes: about 0.5 of s at N = 32). Choosing between two blobs degrades at N >= 24
  (within 15 deg < 0.6): far-apart blobs cannot compete through local links in 30 ticks.
- B4: dark arrow length < 0.1 at every N.

**Motion school design (`vision/motion.py`), added before its runs.** Textured surround (blobs or gratings) turning at v(t) ommatidia per
tick (|v| <= 0.5, steps and ramps), new texture every 40-80 ticks; teacher v / 0.5 on every slice (dip code, read as the mean). Train at
N = 12, 3,000 steps, seeds 1-3. Tests: 160 ticks of one texture, N = 6-32, textures mixed / blobs / gratings / one bar (bar never trained).
- M1: at least 2 of 3 seeds learn: N = 12, mixed, sign agreement >= 0.9 (where |v| > 0.2), correlation >= 0.8, RMSE <= 0.3.
- M2: the same at every N (speeds are in ommatidia per tick and the rule is local), within 0.05 in sign agreement.
- M3: one bar (unseen) is worse and gets worse with N (motion is only seen where the bar is, and the mean is diluted): sign about 0.75.
