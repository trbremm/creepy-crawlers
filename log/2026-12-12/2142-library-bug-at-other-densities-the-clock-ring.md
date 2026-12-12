## 2026-12-12 21:42 — Library bug at other densities: the clock ring and the legs break it


Results of the design in LOG 2026-12-12 21:11 (`library/bug_density.py`, 123 runs × 10 fresh food worlds 300000–300009, 4-CPU cloud container, ~40 min). Raw: `library/results/bug_density/*.json`. Food eaten per 60 s day, mean of 10 worlds; one fresh cloud per world. Bugs A, C have 4 segments, B 8.

**Controls.** Exact 1x: A 13.3, C 11.9, B 8.6. The same bugs as a **1x cloud** (every module jittered 0.05, no density change): A 0.1, C 1.5, B 0.0. The toy bugs are exact-1x boards: a jitter of 0.05 alone kills them.

**One module off 1x, the rest exact** (½x / 2x / 3x):

| module | A | C | B |
|---|---|---|---|
| clock ring (wave invert, 7 slices) | 4.6 / 0.2 / 0.2 | 5.9 / 0.0 / 0.9 | 2.0 / 0.0 / 0.0 |
| legs (leg_s2, leg_s3) | 1.4 / 4.8 / 5.7 | 0.3 / 3.4 / 2.2 | 0.7 / 2.8 / 3.5 |
| wave chain | 6.9 / 12.4 / 12.8 | 4.8 / 11.7 / 12.1 | 4.3 / 8.4 / 8.7 |
| twist (angle) | 8.6 / 13.5 / 13.6 | 8.3 / 10.1 / 10.6 | 7.0 / 8.7 / 8.3 |
| seek (seek_v3) | 9.8 / 11.2 / 11.2 | 10.1 / 9.8 / 10.5 | 8.9 / 9.1 / 9.1 |
| cord (relay) | 11.1 / 10.2 / 9.8 | 8.9 / 10.3 / 8.5 | 7.5 / 5.8 / 4.5 |

**Every module off 1x:** 0.0–0.1 food at every density for all three bugs. With all four field swaps (wave + clock, twist, seek, cord) still ≤ 4.6 (legs). **All but the legs off 1x, with the four swaps:** ½x 7.1 / 7.4 / 5.2, 2x 8.8 / 8.0 / 6.5, 3x 9.3 / 7.8 / 6.5 (A / C / B), i.e. 55–76% of exact 1x.

**Why the clock dies** (`library/clock_ring_probe.py`, ring alone, 5 clouds per density, results in `library/results/bug_density/clock_ring_probe.txt`): the old wave_invert_s2 and s3 rings switch to a period 2–5 chatter at 2x and 3x in 20/20 clouds (design period 16) and die in 2/5 (s2) of the ½x clouds; at 1x s2 dies in 2 of 4 jittered clouds and s3 in 1. The field parts keep period 16–17: wave_invert_field_s2 in 19/20 clouds over ½x–3x, field_s3 19/20 (one cloud at 12), field_s1 17/20. wave_invert_avg_s2 also holds (period 17–18, 20/20), avg_s3 chatters at 2x–3x, avg_s1 never rings.

**Against the predictions.** (1) Legs kill the bug at ½x: right (0.3–1.4 food). Seek costs half: wrong, seek costs 0–25%. Wave and twist cost little: half right; the wave chain costs 40–65% at ½x, and the clock ring, which I did not expect to matter, kills the bug at 2x–3x outright. (2) 1x-only until legs get a field school: right, and also until the clock is a field part. (3) Swaps help only inside their module: the whole bug stays near 0 with legs off 1x: right.

**Reading.** The creature question gives a different ranking from the parts alone. The clock (a self-sustaining ring, a limit cycle) is the most fragile thing in the bug: the part passes its chain test at 2x but rings at the wrong mode when closed on itself. The field wave invert fixes that. Leg is the remaining blocker and has no field version yet.

**Next.** Field leg school (`FIELD=1 JOB=leg`, seeds 1–4, 3,000 steps × 3 rounds, running). Each swap alone in its own module (MODS=X SWAP=X) to see whether each field part beats the old one inside the body. Then the clock swap into the toy (period check against the browser).
