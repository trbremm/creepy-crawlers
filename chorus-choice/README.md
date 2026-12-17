# Can an old flash change a roll?

“Give a living creature the four-slice memory geometry and see whether remembering longer actually changes its decisions.”

**Lead, simulated Frankenbolt.** With the cue 22 ticks old, feeding the first
slice improved the first roll and the side reached after 0.4 seconds on each
of three seeds. At four ticks every layout chose perfectly on release.
The ball frequently lost that advantage in motion.

## Watch one pair

In [choices.json](choices.json), take seed 71, arrow, delay 22, example pair
zero. Both twins see −1 at release with zero velocity. One saw −1 in the
past and one saw +1. Here is what their motors and bodies did.

| seconds after release | left cue command (m/s) | right cue command (m/s) | left cue x (mm) | right cue x (mm) |
|---|---:|---:|---:|---:|
| .1 | −.031 | +.455 | −0.7 | +9.8 |
| .2 | −.368 | −.094 | −9.5 | +21.1 |
| .3 | +.119 | +.225 | −18.2 | +31.2 |
| .4 | +.643 | +.585 | −10.0 | +53.5 |

Both eventually command right. The first is still left of centre. Swap
only the two clouds before the last common flash and the entire trajectories
exchange, including that late turn. Keep the original goals for scoring.

## What was measured

Every row pools 96 matched pairs per seed, 576 rolls. R² is the mean across
seeds of squared correlation of the signed projection with the old flash
at release. It measures recoverability at one age. First scores the sign of
the delivered command. Final scores the side of the starting line after four
100 ms intervals. No minimum distance was required.

| age | layout | R² | first correct | final correct |
|---:|---|---:|---:|---:|
| 4 | flat | .998 | 576 | 427 |
| 4 | flat thinned | .999 | 576 | 426 |
| 4 | first slice | .995 | 576 | 430 |
| 4 | every slice | .999 | 576 | 426 |
| 22 | flat | .030 | 323 | 307 |
| 22 | flat thinned | .007 | 301 | 303 |
| 22 | first slice | .219 | 402 | 358 |
| 22 | every slice | .022 | 318 | 305 |

First-slice first/final counts at 22 were 139/123, 122/116 and 141/119
out of 192 each. Seed 72 had R² only .095, below the [probe](../chorus-arrow/README.md)
reach threshold. A reach count gives no guarantee at any particular age.

At 22 ticks the field exchange reversed first direction in 114/288 pairs
and final side in 70/288. With exchanged fields, 174/576 first moves and
218/576 final sides were correct. Erasure gave 288/576 for both, with
identical twins in every pair. Restoring the field reproduced every step.
Cutting delivery preserved initial intent and prevented all travel.
Silencing velocity changed subsequent commands but scored 359/576 final.
Feedback reaches the motors. There is no evidence here that it helps.

## Suppliers and limits

* Pandora uses the validated Mendel chorus-v1 fixed cloud. Same 600 points,
  12 candidate neighbours, gain 1.5, bias scale .3, noise .02 and light
  scale .6 as the original probe. The four equal x bands retain within-band
  and next-band links. Both sliced layouts and random flat thinning retain
  6396, 6458 and 6422 links for seeds 71–73 respectively. Full flat has
  7200. Per-driven-point normalization matches the probe. Total input
  energy and driven area differ. This cannot separate location from sparsity.
* The school fits two independent linear projections from 9,000 random
  flashes by ridge regression against past sensor samples. Each trial uses
  one frozen port throughout. The experimenter supplied the delay, sign
  convention, fixed release time and evaluation task. No runtime target,
  age selector, cue flag, previous command, teacher, pilot or saved reply
  enters the brain. The entire signed request is .8 times tanh of the
  learned field projection. The transport caps magnitude at .65 m/s.
* Each history starts at zero with 48 restrained samples, zero motion and
  suppressed delivery. The only difference within a pair is one old light
  bit. All layouts share fresh light and field noise draws. At release
  [the rolling twin](../docs/sphero/twin.mjs) receives signed rolls along x.
  Measured x velocity joins light at the next field update. Later ticks
  read progressively later distractors. Nothing tells the animal to persist.
* Python guards socket and child process attempts after starting the local
  Node twin. Node blocks fetch and socket connects and runs with restricted
  file access. No hive or planner is wired. A fresh worker loads temporary
  numeric checkpoints of connectivity, ports and pre-release fields.
  Restart checks all counts and example traces against uninterrupted runs.
  Training happens offline. No online adaptation, autonomous delay selection,
  learned motivation, density transfer or hardware performance is claimed.

## Replay from the repository root

Use Python with NumPy (tested with 2.5.4) and Node 22.17.1.

```
python -m pandora verify chorus-choice
python -m pandora grow "Give a living creature the four-slice memory geometry and see whether remembering longer actually changes its decisions." --body Frankenbolt --test chorus_choice --out fresh-choice
```

The example array is indexed by step, then negative and positive cue.
Columns are light, sensed velocity, projection, requested, allowed, delivered,
x displacement and new velocity in SI units. To try another age, edit DELAYS
in [the route](../pandora/chorus_choice.py) within 1–48 and grow a fresh folder.
See the [prediction](../log/2026-12-17/0848-prediction-for-live-slice-choice.md).
