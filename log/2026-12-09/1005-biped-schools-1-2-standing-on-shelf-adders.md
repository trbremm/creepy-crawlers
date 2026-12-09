## 2026-12-09 10:05 — Biped schools 1-2: standing on shelf adders; walking round 1


Design and predictions: log 2026-12-09 09:20. Code: `biped/world.py`, `board.py`, `brain.py`, `run.py`, `gainschool.py`, `evaluate.py`.
Code changes on the way: `board.PartAdders` batches n copies of the shelf adder into one block-diagonal strip (checked against
`density.DenseStrip` per copy: max difference 6e-8). Side find: `fly/fly.py`'s `ExactAdders.step` returns the NEW sum, so the fly's
"exact" arm had no port lag (mine returns the previous one). Not fixed in fly/ (other thread's code); noted here.

**School 1, stand** (`JOB=stand SEED=1,2,3 GENS=60 python biped/gainschool.py`; 12 pairs, 4 worlds of 8 s per generation, pushes up to
±150 N, exact sums + Gaussian error 0.02 per adder output; about 10 min per seed). The three seeds agree: ankle gain KA 1.9-2.4 per m,
centre of mass held 3-5 cm ahead of the ankle (FOOT_MID .034-.055), torso KT 2.0-3.1. Files `biped/results/gains_stand_s{1,2,3}.json`.

Fresh worlds (`JOB=stand python biped/evaluate.py`, 3 worlds 900-902 x 7 pushes at t = 3 s, 8 s each; shelf adders s1-s3 at
½x, 1x, 2x, 3x density). Share of worlds still standing at 8 s:

| gains | exact | parts 1x (s1/s2/s3) | 2x | 3x | ½x |
|---|---|---|---|---|---|
| s1 | .71 | .71 / .71 / .71 | .71 / .67 / .71 | .52 / .71 / .62 | .43 / .29 / .24 |
| s2 | .71 | .62 / .43 / .67 | .71 / .67 / .67 | .71 / .71 / .67 | .48 / .29 / .33 |
| s3 | .57 | .57 / .57 / .57 | .57 / .57 / .57 | .57 / .57 / .57 | .33 / .29 / .29 |

By push (every arm at 1x-3x): no push 1.0 everywhere; forward pushes 50-150 N held (1.0 in most arms; s2 gains drop some at 100-150 N
with parts); **backward pushes of 100 and 150 N fall in every arm, exact sums too**, and 50 N back falls with s3's gains.
Reading: the board stands on the shelf adders as well as on exact sums at 1x-3x (9 adder x gain pairs); ½x loses (as every shelf
part). The backward limit is the body: Walker2d's ankle is at the heel, so a planted foot has no lever against a backward fall. It needs a step.
Prediction 1 (≥3/4 of pushed worlds at 100 N): **partly**: forward yes, backward no.

**School 2, walk, round 1** (`JOB=walk SEED=1 GENS=60 FMAX=100`, commands 0.4-1.2 m/s, pushes on half the worlds). Seed 1 done
(`gains_walk_s1.json`); seeds 2-3 stopped (superseded by round 2). Before schooling the hand gains walked BACKWARD at about 0.8 m/s
whatever the command (stable, alternating, also on parts). Seed-1 gains, world 901, 10 s:

| command | exact: up, m, speed | parts s1 1x: up, m, speed |
|---|---|---|
| 0.5 | 10 s, 5.7 m, .67 | 10 s, 6.2 m, .73 |
| 0.8 | 10 s, 6.0 m, .70 | 10 s, 6.4 m, .76 |
| 1.1 | 10 s, 7.0 m, .85 | 10 s, 8.0 m, .99 |
| 0 (step in place) | falls 5.1 s | falls 7.7 s |

Every step alternates (alt 1.0), steps 0.35-0.37 s. Speed follows the command only weakly (0.67 → 0.85 for 0.5 → 1.1), and it cannot
stop: the school never asked for speeds under 0.4. One world, one seed: a hint, not a result.

**Next:** round 2 of the walk school (speeds 0-1.2 including 0, one change of command mid-world, scored on tracking the 0.5 s mean
speed; 3 seeds started from round 1's seed-1 gains, `TAG=_r2`), then fresh-world tests on parts at ½x-3x, step-in-place push recovery,
and the walk to a mark (fifth adder: commanded speed = 0.8 x distance, capped at 1 m/s).
