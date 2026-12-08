## 2026-12-08 17:32 — Shelf retrain with averaged links: results


Follows the design in LOG 2026-12-08 16:11. Cloud container (4 CPU), not FP-WORKSTN-007. Each run took 2-12 min here.

**Runs.**
- round 1: `AVG=1 JOB=<job> [VER=_v3] SEED=1..3 python library/school.py` for seek (v3), nangle, angle, wave_body, wave_invert, leg, relay,
  mult, antenna (v3); default steps (2,000-4,000; leg 3 rounds x 1,500). 27 runs.
- round 2 (more steps, for parts that came out less precise): nangle and angle 6,000 (`TAG=3x`), seek 6,000 and 12,000 (`TAG=6k`, `12k`),
  wave_invert 12,000 (`TAG=3x`); leg seeds 4-6. 15 runs.
- `python library/rescore.py` (seek/antenna one-tick-late bar), `python library/avg_eval.py <parts>` -> `library/results/avg_eval/*.json`
  (each part on its own job's test at m1, m1 jittered, 0.5x, 2x, 3x), `python library/avg_summary.py` -> `library/results/avg_summary.{json,txt}`.
- composed bug, `STAGE=C NS=4 python library/arena.py` (clock, wave, cord, seek from the library; old legs; 8 seed mixes x 10 worlds):
  `POOL=old`, `POOL=avg`, `POOL=avg OLD_FOR=seek`, `POOL=avg OLD_FOR=relay,invert`, and the shelf after the swap. Logs in `library/results/avg_arena/`.
- code: `school.py` AVG / TAG / wave school; `arena.py` POOL / OLD_FOR; `lib.py` a `held` flag (an averaged part that meets its bar but is
  kept off the shelf); `density.py` DenseStrip like port.Strip; `docs/catalog/build.py` reads `held`.

**Each part on its own test** (ranges over seeds; m1 = trained density; old parts at 2x/3x shown with links averaged at test time;
full table with summed links in `library/results/avg_summary.txt`):

| job (score) | old: ready, m1, 2x, 3x | averaged: ready, m1, 2x, 3x |
|---|---|---|
| relay (followed, 12 slices) | 3/3, 1.00, .08-.83, .08-.58 | 2/3 + 3/3 (relay_dens_norm), .92-1.00, .92-1.00, .67-1.00 |
| wave body (followed, 12) | 3/3, 1.00, .50-1.00, .33-.58 | 3/3, 1.00, 1.00, 1.00 |
| wave invert (followed, 12) | 2/3, 0 or 1.00, ≤.92, ≤.58 | 1/3 (4k steps), 2/3 (12k), 1.00 where learned |
| seek (RMSE, bar .10) | 3/3, .08-.09, .11-.20, .11-.14 | 0/9 (2k, 6k, 12k steps), .107-.14, .11-.14, .11-.16 |
| nangle (cos RMSE, bar .05) | 5/6, .03-.05, .07-.29, .05-.24 | 0/3 (2k), 1/3 (6k: .042), .05-.17, .05-.15 |
| angle (gain RMSE, bar .10) | 2/3, .05 (s2, s3), .09-.63, .06-.63 | 2/3 (2k: .079, .083), 2/3 (6k: .099, .057), .05-.12, .08-.12 |
| leg (walk ratio, bar .8 + turn .7) | 1/6 | 0/6 (best walk .77, turn .29) |
| mult (RMSE, bar .10) | 0/3, .10-.38 | 0/3, .17-.38 |
| antenna (RMSE, bar .10) | 0/3, .11-.14 | 0/3, .14-.18 |

Half density (0.5x) stays weak for both (e.g. relay averaged .58-1.00, old .00-.50; seek .15-.29 both).

**Longer bodies.** Averaging changes how parts extrapolate in length too, in both directions: wave body averaged seeds 2 and 3 follow 96
slices alone at 100% (old 26-30%), but with a port every 6 slices seeds 1 and 3 drop to 15-24% (old 94-100%). The averaged relays lose the
96-slice board with joins every 4 (12-66%, old 51-100%).

**Composed bug** (food per minute, median of 8 mixes, min-max): old parts 15.35 (14.3-16.7); all averaged 10.9 (9.3-15.0); averaged with
the old seek 15.35 (14.3-16.8); old relay and wave with the averaged seek 10.0 (8.8-14.3). The averaged seek alone costs a third of the food;
the averaged clock, wave and relay cost nothing. After the swap (shelf as below): 15.40 (14.5-16.6).

**Swap rule and swaps.** A new part goes on the shelf if it meets its bar and matches or beats the worst ready old part of its job on every
test on the datasheet; then the old parts of that job are marked superseded (kept on disk). Swapped:
- relay -> `relay_avg_s3` (12: 1.00, 24: .96, 96 joins: .66; old worst 1.00 / .92 / .51)
- wave body -> `wave_body_avg_s2` (every test 1.00, 96 alone included)
- nangle -> `nangle_avg3x_s2` (.042; old worst ready .043)
Everything else keeps its old parts; averaged parts that meet their bar but not the rule are flagged `held`. One seed per swapped job:
the shelf has less seed variety for these three now.

**Against the predictions.** 1 mostly wrong: ready counts held only for wave body (3/3) and angle (2/3); relay 2/3 (3/3 with the 15:09 school),
nangle 0-1 of 3 against 5/6, seek 0/9 against 3/3. The averaged rule plus mixed density costs precision at the trained density for the
cells, and three times the steps does not buy it back for seek (.107-.12 at 6k and 12k). 2 right: the averaged parts keep their score at 2x
and 3x (within 1.5x of m1 in most seeds), the old ones mostly do not. 3 right. 4 roughly right.

**What it means.** Averaging works for the chains (wave, relay: travelling signals) and costs precision in the small cells (seek, nangle,
angle), which seem to rely on fine tuning of their 16 points. Bugs only use the native density today, so the swap is about the rule, not a gain
in the bug (15.35 -> 15.40). Next options: train cells at mixed density but fine-tune at m = 1 at the end; or give cells more points per slice
(averaging over 16 may be too few to smooth); or keep cells summed and require averaging only for chains.
