## 2026-12-09 10:49 — Biped schools 2-3: walking and walking to a mark on shelf adders


Follows log 2026-12-09 10:05. Design and predictions: 09:20.

**Code changes.** `run.py`: a `track` score (body speed averaged over 0.5 s against the command, after 1.5 s). `gainschool.py` round 2:
commands drawn from {0, U(0, 1.2)} and changed once mid-world, scored on `track`. `brain.py`: `Walk` has a fifth adder for walking to a
mark (commanded speed = clip(0.8 (mark - x), ±1 m/s), its arrow x = 0.4 per m/s) and, after round 2, **PIN=2**: the placement sum
(CD d + CV (v - cmd)) gets its own input scale 2 (was 0.25) and the constant A0 is added after the adder. Same law (checked: exact sums give
the same run to 3 decimals with PIN=0 and PIN=2); the speed term was 0.03 arrow, the size of the adder's own error. No retraining.

**Round 2 gain school** (`JOB=walk SEED=1,2,3 GENS=60 FMAX=100 SECS=10 INIT=gains_walk_s1.json TAG=_r2`; ~12 min per seed). All
three seeds start from round 1's seed-1 gains, so they differ in ES noise and worlds only. Files `biped/results/gains_walk_s{1,2,3}_r2.json`.

**Fresh worlds** (`JOB=walk NWORLD=2 TAG=_pin2 python biped/evaluate.py`; worlds 900-901; per world 7 tests: commands 0, 0.4, 0.8 m/s
for 10 s; ±100 N shove at 5 s while walking 0.6; marks at 2 and 4 m, 12 s). 3 gain seeds × (exact, shelf adders s1-s3 × ½x/1x/2x/3x).
`biped/results/eval_walk_pin2.json` (and `eval_walk.json`, the same before PIN=2).

| | exact | parts 1x | 2x | 3x | ½x |
|---|---|---|---|---|---|
| still up at the end (of 42 / 126 each) | .95 | .98 | .96 | .96 | .17 |
| by gain seed, parts 1x-3x | | s1 .98, s2 .94, s3 .98 (126 each) | | | |
| shoved ±100 N while walking, parts 1x-3x | | .93 of 108 | | | |
| steps alternate (alt) | 1.00 | 1.00 | 1.00 | 1.00 | |
| mark: median miss / within 0.5 m | .15 m, 9 of 11 | .38 m, 23 of 36 | .56 m, 15 of 33 | .57 m, 15 of 35 | falls |

Speed, parts 1x, no push (median of 18 worlds; range): command 0 → 0.07 (0.01-0.19); 0.4 → 0.27 (0.11-0.43); 0.8 → 0.47 (0.35-0.61).
Exact sums are compressed too (s3 gains .06 / .39 / .51). Before PIN=2 the parts gave the same up rates within a few points and
the same compression; PIN=2 helped some arms (mark miss s1 gains/adder s1 3x .80 → .40) and not others.
Bad arm: adder s3 at 2x walks slowly BACKWARD at every command (-0.18 to -0.08 m/s) with every gain seed, so it misses the 4 m mark by 2-5 m.
Its bias is not in the placement sum (PIN=2 did not cure it): probably the torso servo (lean sets the speed).

**Against the predictions (09:20).**
1. Stand: forward pushes yes (86-90% at 100-150 N on parts), backward no (0% at 100-150 N, exact too): **partly**. A body limit.
2. Walk: stays up 10 s in 3/3 gain seeds with exact sums (95%) and on parts at 1x (98%), 2x-3x (96%), every step alternating:
   **yes**. Speed within 0.2 m/s: **no** (compressed: 0.8 asked gives 0.35-0.61).
3. The hand gait switch as weak point: not tested apart yet; ½x density fails first (17%).
4. Mark within 0.3 m in ≥ 2/3: **no on parts** (median 0.38 m at 1x; within 0.5 m in 23/36), yes on exact (0.15 m).
Untested: stepping to catch a backward shove on a standing biped (the walk board at command 0 fell after a 150 N backward shove, 1 world).

**Against 12-01** (same body except the hip range, same simulator): there no learned controller alternated steps; the oscillator volume fell
in 3/3 seeds after 2-3 s. Here the board on shelf parts trained for a fly stays up in 96-98% of fresh pushed worlds at 1x-3x.

**Toy:** `docs/biped/` (recorded runs, `WALK_GAINS=biped/results/gains_walk_s3_r2.json python biped/export_js.py`, adder s1 at 1x unless named).

**Next:** speed precision (find the biased adder: swap adders one by one, as the fly thread did; the sleep probe `CALIB=probe`);
a school for the gait switch (a touch-triggered flip, or the clock ring entrained by touch); a step to catch a backward shove (stand →
step); uneven ground and slopes.
