## 2026-12-08 14:48 — Lamina results (2 of 3 learn, exact at every eye size); medulla on the frozen lamina: design and predictions


**Lamina results** (`SEED=1..3 python vision/lamina.py`, 2,000 steps; raw `vision/results/lamina_s*.json`). Correlation with the
change signal / RMSE, 64 sequences x 120 ticks per cell:

| seed | bearing scenes, N = 6 -> 32 | motion scenes | flicker (never trained) | still: mean output |
|---|---|---|---|---|
| 1 | 0.00 (constant output) | 0.02-0.03 | 0.00 | 0.003 |
| 2 | **0.96-0.97 / 0.06-0.07** | **0.98 / 0.05-0.07** | **0.98 / 0.05** | 0.014-0.018 |
| 3 | **0.96-0.97 / 0.06-0.07** | **0.98 / 0.05-0.07** | **0.98 / 0.05** | 0.012-0.014 |

Predictions: P1 failed (2 of 3, not 3 of 3): **seed 1 again settles to a constant output**, as it did in every strat.py motion arm. It
is the same part start (`leg.Part(1)`) each time, so seed 1 looks like a bad start for these ring tasks. P2 held: no change at all from
6 to 32 units. P3 held (flicker 0.98, still <= 0.018). P4 failed the good way: RMSE 0.05-0.07, no lag trouble.
**The lamina is a ready part in 2 of 3 seeds** (bar: exact at its trained size in every seed is not met because of seed 1).

**Medulla design (`vision/medulla.py`, step 2).** Two-layer column stack at equal spacing (`strat.py`, `MOIRE=0`, no hold, no delay):
layer 0 = the trained lamina, frozen, hearing brightness; layer 1 = the medulla part, trained, with **no input of its own** (it hears
only the lamina through distance links). Target as motion.py (every column v / 0.5; the eye's number is the mean). 3,000 steps, N = 12.
- Arm **trained**: medulla seeds 1, 2, 3 on lamina seeds 2, 3, 2 (`LSEED`).
- Arm **random**: medulla seeds 1-3 on an untrained frozen lamina (the lamina part's start): does the lamina school matter?
- References: motion v2 (one ring + hand high-pass, 3/3, sign 0.96-0.97, slow 0.71-0.78); flat two-stratum (2/3).

**Predictions.**
- Q1: trained arm learns in at least 2 of 3 (sign >= 0.9 at N = 12 mixed), matching motion v2 within 0.05, with no hand-made input.
- Q2: random arm learns in at most 1 of 3, and worse.
- Q3: trained arm holds from 6 to 32 units within 0.07 in sign.
- (Lamina seed 4 also run, to see whether seed 1's failure is a one-off.)
