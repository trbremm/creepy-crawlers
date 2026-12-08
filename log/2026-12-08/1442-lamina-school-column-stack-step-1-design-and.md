## 2026-12-08 14:42 — Lamina school (column stack step 1): design and predictions


Owner 14:41 "yes" to starting revision 2 (`vision/PLAN.md`), step 1.

**Design (`vision/lamina.py`).** The eye ring (one shared slice part per ommatidium, ring closed, brightness input only, no mirror pair)
trained so each column outputs its own change since the last tick, 4 (b(t) - b(t-1)) clipped to [-1, 1]. Scenes half bearing-type
(blobs appearing, vanishing, drifting), half motion-type (turning textures). 2,000 steps, batch 32, 80 ticks, N = 12, seeds 1-3.
Tests at N = 6-32: bearing, motion, plus two kinds never trained: FLICKER (whole eye steps between levels) and STILL (output must be 0).
Its use: step 2 trains the medulla on this frozen layer instead of the hand-made high-pass input of motion v2.

**Predictions.**
- P1: 3 of 3 learn: N = 12 correlation >= 0.9 on bearing and motion scenes.
- P2: holds at every N within 0.05 in correlation (the job is per column and in time, hardly spatial).
- P3: flicker followed (correlation >= 0.85); still: mean |output| < 0.05.
- P4: the weak spot will be the one-tick lag (the volume's leak smooths): RMSE 0.15-0.3 even where correlation is high.
