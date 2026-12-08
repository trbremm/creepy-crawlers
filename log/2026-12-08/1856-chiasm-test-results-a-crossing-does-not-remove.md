## 2026-12-08 18:56 — Chiasm test: results, a crossing does not remove the handedness; the mirror pair does


Follows "Chiasm test (plan rev. 2 step 3): design and predictions" (18:09). 15 runs (5 arms x seeds 1-3), 3,000 steps each, cloud CPU,
about 10-15 minutes each. Raw: `vision/results/chi_<arm>_s<seed>.json`, summary `vision/results/chi_summary.txt` (`python vision/chi_summary.py`).

**Median bearing error (deg), 1 blob, density 1, trained at N = 12** (signed mean error in brackets for N = 6 and 32):

| arm | seed | N = 6 | 8 | 12 | 16 | 24 | 32 |
|---|---|---|---|---|---|---|---|
| one ring | 1 | 42 (+43) | 34 | 6 | 19 | 43 | 50 (-49) |
| one ring | 2 | 40 (+40) | 25 | 4 | 20 | 49 | 64 (-64) |
| one ring | 3 | 59 (+58) | 52 | 7 | 24 | 43 | 47 (-48) |
| mirror pair | 1 | 5 | 4 | 4 | 4 | 3 | 5 |
| mirror pair | 2 | 5 | 3 | 4 | 4 | 4 | 2 |
| mirror pair | 3 | 112 | 4 | 4 | 6 | 3 | 6 |
| stack, no crossing | 1 | 41 (-40) | 32 | 6 | 22 | 45 | 53 (+54) |
| stack | 2 | 43 (-43) | 34 | 5 | 12 | 30 | 41 (+41) |
| stack | 3 | 42 (+43) | 29 | 6 | 27 | 48 | 53 (-53) |
| chiasm, two parts | 1 | 55 (-55) | 41 | 7 | 35 | 44 | 54 (+54) |
| chiasm | 2 | 57 (-58) | 41 | 5 | 24 | 48 | 56 (+55) |
| chiasm | 3 | 58 (-57) | 38 | 5 | 27 | 46 | 54 (+54) |
| chiasm, one part (tied) | 1 | 5 (-4) | 4 | 6 | 8 | 18 | 30 (-30) |
| tied | 2 | 10 (-10) | 15 | 5 | 17 | 35 | 44 (+44) |
| tied | 3 | 33 (-33) | 31 | 5 | 22 | 42 | 42 (+42) |

Density 2 and 3 give the same picture (within a few degrees). Density 0.5 (trained): mirror pair 7-17 deg at N = 8-32; others as above
or worse. 2 blobs at density 1: mirror pair 11-17 deg at N = 8-32; the others 13-19 at N = 12 and 20-60 elsewhere.

**Against predictions.**
- P1 held: the one ring fails off its size in 3 of 3 (40-59 deg at N = 6, 47-64 at N = 32).
- P2 held, better than before: mirror pair 2-6 deg at N = 8-32 in 3 of 3, densities 1-3; under the rule it is also fine at N = 6 in 2 of 3
  (the summed version failed N = 6 in 3 of 3).
- P3 held: the plain stack fails like the one ring.
- P4 failed: the chiasm with two own parts is no better than the plain stack (38-58 deg at N = 6, 54-56 at N = 32, 3 of 3).
- P5 partly: the tied chiasm is the only stack that helps, and only in 1 of 3 seeds well (seed 1: 4-8 deg at N = 6-16, but 18 and 30 at
  N = 24 and 32), 1 of 3 partly (seed 2: 10-17 deg at N = 6-16), 1 of 3 not at all.
- P6 held: half density costs bearing little (mirror pair 7-17 deg).

**Reading.**
1. **A crossing does not make an eye symmetric.** Running part A and then the mirror image of part B is still a handed system: its mirror
   image is mirror-A then B, a different machine. Only a sum over both (the mirror pair, two copies side by side) is symmetric. With two
   free parts, training just finds another handed solution (the bias sign even flips between seeds: the handedness is learned, not built in).
2. **Tied helps a little** because with one part the two handednesses partly cancel; it is not exact, and the seed decides.
3. **The off-size failure is a rotation that grows with distance from N = 12** (signed error +40..+58 at N = 6, -47..-64 at N = 32 for the
   one ring): the eye learns a fixed shift in columns and compensates it at its trained size only.
4. In real insects the chiasm keeps the map in order between layers whose wiring flips; it is not a symmetry device. For bearing, keep the
   mirror pair (now trained under the averaging rule, 3 of 3).

**Next.** Plan step 4 (relay ribbon) or step 5 (parallel maps). The mirror pair under the rule is the bearing eye to use.
