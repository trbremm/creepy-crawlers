# Frankenbolt Prism

Prism rolls in Aster's shoebox twin. Can the stress spreading between
neighbouring bonds tell him which returning memories deserve to change
his next learning window?

## Try the first turn that changed

From the repository root, compare the lines at tick 139.

~~~powershell
python -m pandora.prism_play --seed 1201 --steps 140
python -m pandora.prism_play --seed 1201 --steps 140 --mode unit
~~~

Both start at speed 20 and heading 37 degrees. At 13.9 seconds the two
rounded headings are -128 and -127 degrees at speed 20. Until then the
body received identical commands. Try seed 1209 or change the switch.
`unit` keeps transmission gain at one. `noFlowCredit` removes the
local weighting of credit. `equal` removes the survival weighting.
Each command starts a new life. The printed gain is the mean before
adjustment. Write is the multiplier for the current experience.

At tick 138 look at the five returning memories. Keeping the write
from 12.9 s reduced squared forecast error on 10 bonds and increased it
on 97. The next write, from 13.0 s, helped all 107. The play instrument
compares the current forecast against deleting one surviving contribution
with the same subsequent inputs and gains. It ignores differences below
1e-12 and checks the pooled error against the volume. The bonds project
the same two-dimensional velocity and are correlated. The heading
difference at tick 139 reflects the whole history of feedback. This
comparison does not attribute the turn to those five memories.

## What went into the brain

* From the return study in thread 01a27f40-57c0-7911-a121-a0439e10c661
  (research/frankenbolt-return, 72ee2783) come the temporal window and
  six rounds of regulated transmission. Aster already has two clocks.
  The original inspection tissue felt changes in bodily need. Here each
  bond feels the reduction in squared velocity forecast error since
  the last sample. This is a new interpretation of stress.
* From thread 01a27169-9b09-7643-829a-ae79f1a92e3e come the [oriented
  forecast and dormant tags](../frankenbolt-aster-resonance/README.md).
  The key describes roll relative to earlier velocity. A return must
  first leave the old angular neighbourhood and then re-enter it.
  Each intervening write contracts the old contribution. Its surviving
  RMS effect on the forecast selects past consequences of comparable
  strength. The estimated magnitude relative to the running average,
  capped at two, weights the return. Timestamps support the audit and
  physics. Elapsed age does not select credit.

[The volume](../volumes/prism.mjs) passes each stress change through
the mean of bonds sharing an endpoint, including itself, and a saturating
response. It also propagates the derivative for a uniform disturbance.
Weak responses raise future transmission gain. Stress and recent
surprise add drive. The bounds and reference sensitivity are designed.

At a return, each bond compares its error with the error after removing
the old contribution. The local multiplier is 1 + 5 times the absolute
propagated pulse. The signed differences combine across bonds and train
the original phase tag. This affects future writes, which change forecasts
and the forces acting on the body. The timing rule learns during life.
There is no booth label, reward instruction, position or score in the
brain. This body has no inspection booths or pressure pads. Whether
it could switch between conflicting booth memories remains open.

## Evidence

[Prediction](../log/2026-12-16/1933-prism.md) · [Request](request.json) ·
[Genome](genome.json) · [One lifetime](life1201.json) · [Trials](trials.json) ·
[Means](results.json) · [Independent verification pending](../debt/pool/2026-12-16-prism-local-gain-feedback-changes-rounded.md)

[Pandora](../pandora/prism.py) grows the [Mendel genome](../mendel/prism.py)
and runs 16 matched worlds of 24 seconds per arm, seeds 1201 through
1216. Each arm rolls in its own world. For the forecast comparison
each also starts over and receives Prism's exact packets. Changing
one old write in the audit holds later inputs and gains fixed.
The same initial command is required of every arm. Restart checks
use a fresh offline worker with the saved midpoint and remaining
packets, comparing every output and the entire final brain.
The [pilot](../frankenbolt-prism-pilot/README.md) exposed a control
that also switched off a body force. Its bypass row is excluded.

~~~powershell
python -m pandora verify frankenbolt-prism
python -m unittest pandora.test_prism pandora.test_aster_resonance
~~~

For a fresh build use the exact request in request.json with
`python -m pandora grow "ORIGINAL GOAL" --body Frankenbolt --test prism --out fresh-prism`.
No hardware connection is required.

## Results from 112 simulated lives

| Rule | Mean 4 cm cells visited | Mean longest powered stall (s) | Forecast RMSE on Prism packets |
|---|---:|---:|---:|
| Prism | 8.375 | 1.0250 | .073930 |
| Unit transmission | 8.375 | 1.0125 | .073921 |
| No local credit weighting | 8.250 | 1.0875 | .073852 |
| Equal return weights | 8.188 | 1.1375 | .073843 |
| Age weighting | 8.313 | 1.1375 | .073815 |
| Immediate feedback | 8.250 | 1.2000 | .074650 |
| Steady glands and writes | 7.938 | 1.0125 | .072300 |

All 16 midpoint restarts and the full replay matched. The disconnected
workers recorded zero network attempts. Independent omission replay
checked 3,588 returns. Removing local credit weighting changed 562 of
3,840 matched commands. Holding gain at one changed 41 in nine worlds,
including 25 in world 1209. Prism tied unit gain on coverage. Steady
modulation gave the lowest matched forecast error. Even spreading of
the same total write gain in the second half also beat the learned
schedule on average (.092118 versus .093384). This is an exploratory
lead at one density. There is no overall performance win.
