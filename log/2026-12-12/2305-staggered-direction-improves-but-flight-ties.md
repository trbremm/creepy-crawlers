## 2026-12-12 23:05 — Staggered direction improves but flight ties

[Prediction](2303-prediction-for-two-staggered-retinal-rings-and.md) and [geometric probe](../../fly/rhythm_handoff/vision_check/rings.cjs). Lead for independent testing. No new trained volume.

On six fixed trajectories from the failed always-write flights, the two 12-column rings used the previous tick's local brightness slope to compensate for movement. A shared least-squares estimate of displacement is held through b1 changes. The true head-frame target bearing was used only by the scorer. Over 124 post-wake rising flashes the pooled RMS error was 1.220 degrees with no shift, .431 with one shift, 2.408 reversed and 1.078 doubled. One shift kept all 124 within 1.30 degrees. Between edges quiet RMS fell to 22–39% of straight in individual flights. Mirroring the input reversed both shift and lateral output and kept forward output fixed.

The perpendicular channels idea in BACKLOG 6.4 suggested reading direction on harmonic 1 while estimating displacement from another mode. A first implementation compared the current frame to itself. Identical control scores exposed the bug. After correcting the delayed input, modes 1, 2 and 3 gave .426, .944 and 1.461 degrees. Both lights contribute to each mode. Separating modes did not isolate the two sources.

On fresh live fixture 902483, b1, straight and shifted each caught 12/12, rejected 12/12, passed 12/12 sated and stayed safe 36/36. Mean captures took 1.6131, 1.6149 and 1.6151 seconds respectively. The two experimental arms update only at detected rises. Keep b1. To test whether the small angular improvement matters, vary target size around a measured miss while keeping the same steering opportunity.

From fly/rhythm_handoff/vision_check run python direction.py and python direction.py live. Inspect direction.json for peak moments and direction-live.json for outcomes. Integration base 319eae70, prior schools da3e7db7. The live rerun matched its saved file byte for byte.
