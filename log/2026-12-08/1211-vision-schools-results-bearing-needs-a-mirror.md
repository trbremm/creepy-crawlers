## 2026-12-08 12:11 — Vision schools results: bearing needs a mirror-paired eye to hold at other sizes; motion needs a high-pass input; steer part


Follows the plan and predictions in LOG 2026-12-08 11:30 (`vision/PLAN.md`). Cloud, 1 thread per run, 3 seeds per arm.
Raw files: `vision/results/` (`bearing_test*.json`, `motion_test_d.json`, `steer_s*.json`, per-seed logs); weights `vision/runs/`.

**Bearing, three versions (train N = 12 unless said; tests: 64 scenes per cell, one scene held 60 ticks, ticks 30-59).**

| version | N = 12, 1 blob: error / len | N = 12, 2 blobs: within 15 deg | other N, 1 blob: median error | arrow length at N = 8 / 24 / 32 |
|---|---|---|---|---|
| raw brightness dipole (no school) | 2-4 deg / 0.22 | 0.55 | 2-4 deg (all N) | 0.20 / 0.17 / 0.19 |
| v1 one ring, N = 12 (`bearing_s*`) | 3-6 deg / 0.94-1.00 | 0.52-0.78 | **24-67 deg** (N = 6, 8, 16, 24, 32) | 0.66-0.71 / 0.47-0.54 / 0.41-0.46 |
| v2 one ring, N in {8, 12, 16} (`_mix`) | 4-6 deg / 0.95-1.02 | 0.52-0.62 | 7-16 deg at 8 and 16; **37-45 deg** at 24 and 32 | 0.84-0.86 / 0.75-0.87 / 0.66-0.80 |
| **v3 mirror-paired ring, N = 12 (`_mir`, `MIRROR=1`)** | **3-4 deg / 0.99-1.01** | **0.88-0.90** | **2-4 deg at 8, 16, 24, 32**; fails at 6 (37-124 deg) | 0.50-0.67 / 0.33-0.46 / 0.16-0.20 |

Dark arrow: 0.01-0.06 in every version and N.

- **What went wrong in v1.** The learned rule has a handedness: the volume's axis term (`G dz/d`) lets a point hear the neighbour ahead
  differently from the one behind, so the bump the rule builds is shifted round the ring. At N = 12 training calibrates the shift away;
  on any other ring the shift is a different angle, so the arrow points 25-65 deg off. Training on three sizes (v2) only narrows it.
- **The cure (v3).** The eye is the part's ring plus its mirror image (the same part, run on the reflected scene, read back reflected),
  averaged. That is a geometric pairing, like the twist tree's mirror-paired motif (LOG 12-08), not a trained part. With no handedness
  left, one blob is pointed at within 2-4 deg on every eye from 8 to 32 units, and the brighter of two blobs is picked 88-90% of the
  time at N = 12 (raw: 55%). Choosing still degrades on big eyes (0.52-0.64 at 24-32): far blobs cannot compete through local links.
- **Still wrong in v3:** the arrow length is not standard on other sizes (0.5-0.7 at 8, 0.16-0.20 at 32, against 1.0). The rule makes a
  bump of fixed width in slices, as predicted. The eye of 6 units fails outright (the reach of 2 slices covers most of the ring).

Predictions (11:30): B1 held (3 of 3 in all versions). B2 failed in v1 and v2 (best 0.78), held in v3 (0.88-0.90). B3 failed in v1/v2
(the direction itself broke, which I did not expect) and held in v3 except N = 6; the length shrinkage was predicted (about 0.5 at 32;
it is 0.2). B4 held.

**Motion (train N = 12; tests 64 sequences x 160 ticks per cell).**
- v1, brightness only (`motion_s1`, 1 seed): **did not learn** (loss flat at 0.4; correlation -0.03 to 0.00, sign 0.48-0.56).
  I stopped this arm after 1 seed.
- **v2, plus a high-pass input** (`DERIV=1`: each unit also gets its change since the last tick, as an insect's lamina; `motion_s*_d`):
  **3 of 3 learn.** N = 12 mixed: sign 0.96-0.97, correlation 0.91-0.92, RMSE 0.24-0.25. On every N from 6 to 32 and every texture,
  sign 0.87-0.98, correlation 0.79-0.94; the bar (never trained) 0.89-0.98. **Weak on slow motion**: `sign_slow` (0.02 < |v/0.5| < 0.2)
  0.71-0.78 at N = 12 mixed, 0.59-0.67 on blobs.
- Predictions: M1 held (3 of 3). M2 held (within 0.05 except blobs at N = 6, 0.06-0.07 lower). M3 failed the good way: the unseen bar is as
  good as the trained textures.

**Steer part** (`vision/steer.py`, 2 slices, arrow -> turn line, 2,000 steps, 3 seeds): turn direction agrees 0.953-0.961 where
|teacher| > 0.2; RMSE 0.37-0.38 (the teacher jumps from +1 to -1 straight behind, which a smooth part cannot follow); dark 0.19-0.24
(teacher 0.3).

Next: stratified moire eye for motion (LOG 11:53, running), the seeing bug arena (running), then the site and a PR.
