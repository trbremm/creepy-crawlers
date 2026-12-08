## 2026-12-08 12:41 — Part library: bug D with ready parts only; the legs are the weak school


Follows LOG 12:09. Same arena and counting (8 random seed mixes × 10 worlds, median of the mixes' means). Files: `library/results/arena_D_ns*_v3seek_leg3.json`, `arena_C_ns4.json`, `arena_Dos_ns4.json`; logs in `library/results/logs/` (arena_D2_*, arena_C_ns4, arena_Dos_ns4, school_leg_s4–s6).

**Bug D again, ready parts only** (seek v3 s1–s3, cord relay s1–s3, wave invert s2, s3, legs all leg s3):

| Bug | 4 seg | 8 | 12 | 16 |
|---|---|---|---|---|
| D, first (legs s2 + s3) | 5.8 | 3.7 | 2.2 | 1.5 |
| **D, ready parts** | **7.1** (5.4–7.8) | 5.0 | 3.2 | 1.8 |
| hand rules | 13.8 | 7.1 | 4.6 | 3.0 |

**Which part costs the food (4 segments only).**
- **C** = every module from the library except the legs (old legs, seed 2 or 3): **15.6** (15.1–16.7). That is above the old bug (12.9–15.0) and the hand rules (13.8).
- **D with the old seek** (library legs, cord, wave, clock): 7.9.
- So the clock, wave, cord and seek from the library are fine in any mix of seeds, and the **library leg is the weak part**. It halves the food even though leg s3 passes its bar (walks 108%, turns 89% of the teacher at steer ±0.5).
  The bar is too easy. A guess, not yet checked: the leg under-responds to the small steer values seek gives while foraging, and the bar only tests ±0.5.

**Three more leg seeds (4, 5, 6), same school.** None ready: walk / turn ratios 0.71 / 0.05, 0.33 / 0.00, 0.01 / 0.02. With seeds 1–3: **1 of 6 leg seeds ready** (L5 failed).
The leg cell has no trained input gains: it hears wave and steer from a field slice one slice away and must make swing and lift from them through its links alone.
Walking straight (reading the wave's sign) is learned in 3 of 6 seeds; turning (the steer scaling the stroke) in 1 of 6.

**Predictions.** L6 failed: D at 4 segments is 7.1, not within 25% of the old bug. At 16, D (1.8) is below the hand rules (3.0).

**Next.**
- Live learning in the bug (owner): leg s2 learns while foraging, biases only; arms frozen / live teacher / node perturbation (`library/live.py`, written, smoke-tested).
- A better leg school: test the leg on the steer values seek actually gives; give the cell a second (steer) field slice nearer the swing slice; more DAgger rounds.
- Antenna in a log arena (`arena.py LOGS=1`, written) despite its bar.
- Tentacle field-port parts (main, PR 31) onto the shelf.
