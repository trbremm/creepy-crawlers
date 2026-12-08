## 2026-12-08 13:23 — Moire in time for motion: design and predictions


**Ask (owner, 13:21, vision thread):** "Moire in time" (after the spatial moire eye failed, LOG 12:31).

**Lesson carried over.** Spatial moire failed because the beat made each place's neighbourhood different, so one shared rule could not
fit. So here both strata keep the **same spacing** (N and N slices, `MOIRE=0`) and the moire is put **in time** instead.

**Design (`vision/strat.py`, new env `HOLD0 HOLD1 OFF0 OFF1`).** Each stratum sees the scene through a sample-and-hold refreshed every
HOLD ticks:
- **tmoire**: stratum 0 every 4 ticks, stratum 1 every 5. The two rhythms beat: their refreshes coincide every 20 ticks, and in between
  the lag between the strata's latest samples sweeps through 0-4 ticks. A motion detector compares the two strata; with a sweeping lag it
  is tuned to fast motion at one moment of the beat and to slow motion at another.
- **tfixed** (control): both strata every 4 ticks, stratum 1 starting 2 ticks later (a fixed lag of 2, same sampling density).
- Reference already run: **flat** (no hold, stratum 1 one tick late; 2 of 3 learned; LOG 12:31).
- Brightness only (`DERIV=0`), `DELAY=0`, `MOIRE=0`, N = 12, 3,000 steps, seeds 1-3; teacher and tests as motion.py (sign, `sign_slow`
  for 0.02 < |v/0.5| < 0.2, correlation; N = 6-32; textures mixed, blobs, gratings, bar).

**Predictions.**
- T1: tmoire learns in at least 2 of 3 seeds (sign >= 0.85 at N = 12 mixed). Lower than flat's 0.95, because each stratum sees only every
  4th or 5th tick.
- T2 (the moire claim): on slow motion tmoire beats the fixed-lag control by at least 0.05 in `sign_slow` (seeds that learned).
  Confidence about 40%.
- T3: tmoire holds across N (within 0.1 of N = 12 from 8 to 32), since the spacing is shared again.
