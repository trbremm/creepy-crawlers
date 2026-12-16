# Which surprises survive silence?

In motion world 35104 the same edit surprised the explorer in two
different ways. On ordinary ground the first error had faded to +.215
when a second observation came in at −1.399. The sign reversed, so
nothing permanent was written for that component. On slippery ground
−2.706 was still present and the new error was −5.578. The explorer
kept the common −2.706 pressure at the original cue, scaled by the .35
yield. One trial can confirm one part of a memory while contradicting
another. [Recorded writes](confirm-history-motion.json), row 3 of confirm,
counting from zero.

[Prediction](CONSOLIDATION-PREDICTION.md) · [Earlier experiment](SURPRISE.md) · [Motion results](confirm-results-motion.json) · [Memory results](confirm-results-memory.json)

## The mechanism worked. The advantage was small.

The explorer predicted each available edit on each eligible parent.
After silence it narrowly beat immediate learning and frozen forecasts
on both school averages. Requiring agreement beat repetition alone only
on motion. Final designs did worse than the frozen explorer in both
schools on average.

| After ten silent intervals | Motion forecast | Memory forecast | Motion exam | Memory exam |
|---|---:|---:|---:|---:|
| Frozen | 3.4266 | 3.0029 | 10.8704 | 17.5668 |
| Elastic alone | 3.4266 | 3.0029 | 10.8704 | 17.5668 |
| Every surprise permanent | 3.4272 | 3.0200 | 11.1412 | 17.6954 |
| Repeat, ignore sign | 3.4217 | 2.9944 | 10.8414 | 17.6027 |
| Require agreement | 3.4200 | 3.0010 | 10.9014 | 17.9737 |

All figures in mm/s², lower is better. Forecast is component RMSE over
the available menu with equal weight per world. Exam is the selected
child's mean of two errors on another world. Against frozen the confirmed
forecaster won 6/12 motion and 5/12 memory worlds. Final child wins,
ties and losses were 1/9/2 and 1/10/1. This is one ordered training
history per school. Small differences in the means are weak evidence.

The most costly near tie came in design life 58212. The rested explorer
predicted 16.933 for a three-sample window on frequency two and 16.941
for a two-sample window on the founder. The new trial lost to a candidate
already measured, leaving a four-sample window. It scored 23.074 on
58224. The frozen explorer tried the founder and obtained 17.078.
This one loss outweighed the 1.112 gain in the other changed memory
choice. A useful next test would ask how well these very small predicted
differences distinguish competing edits.

## What was kept

[Mendel](../../mendel/consolidation.py) validates the starting recipe and
timing. [The explorer](../../volumes/consolidation.py) reuses the oriented
contacts. An elastic pressure contributes to the next forecast alongside
resting shape. Its amplitude halves every three trials and expires after
nine. A later observation checks the same material winner, edit and
recipient face. Compare each component against resting predictions so
temporary relief cannot hide a real repeat. Transfer the smaller agreed
magnitude at the original cue. Consume the pair. A contradiction replaces
the temporary signal. Later pairs can revise rest. These timings, the
sparse cue index and confirmation rule are by design. Experience supplies
the pressures. This is an offline explorer, with no change to the animal.

[Pandora](../../pandora/consolidation.py) replayed 24 archived design worlds
per school from the original frozen imagination checkpoint. Confirmation
wrote eight components in seven motion trials and nine components in
eight memory trials. Nine motion and ten memory component comparisons
contradicted the previous direction. The immediate control exactly
reproduced both earlier final resting shapes. With the confirmation
policy's own chosen experiences forced on the repeat control, its rested
forecast errors were 3.4217 and 3.0001. This check also finds no general
benefit from the sign test.

[Motion history](confirm-history-motion.json) · [Memory history](confirm-history-memory.json) · [Motion checkpoint](confirm-motion.npz) · [Memory checkpoint](confirm-memory.npz)

## What happened when learning continued

A second pass started from the same rested checkpoints. Each policy
learned from its own sixth trial in each fresh world. In the confirmation
arm the active elastic field changed one motion proposal and two memory
proposals versus reading its own resting shape at that moment. Six motion
and four memory components reached rest. Online forecast errors were
3.4190 and 2.9842, with exam means 10.8993 and 18.0452. The repeat-only
control reached 3.4184 and 2.9779. This pass reuses the same trials.

[Fresh measurements](../../pandora/consolidation_trials.py) cover 12 new
design worlds and 12 paired exam worlds in each school. Motion uses the
rotated-angle challenge. Memory uses identical fine-body histories and
resting recall with the oldest omission for design and five other
positions for exams. The twin reloaded at midpoint. The candidate tables
are shared offline measurements. Each policy receives exactly four
material scores, one structural trial on the best material, and its
selected sixth trial. The judge keeps all six eligible and minimizes mean
measured error. Alternative scores and exam outcomes enter only the
audit. These are isolated ports, with no evidence about better driving.

[Motion trajectories](confirm-worlds-motion.json) · [Memory episodes](confirm-worlds-memory.json) · [Motion trials](confirm-trials-motion.json) · [Memory trials](confirm-trials-memory.json) · [Motion choices](confirm-stream-motion.json) · [Memory choices](confirm-stream-memory.json)

## Replay from the repository root

    $env:OPENBLAS_NUM_THREADS=1
    python frankenbolt-horizon/transfer/confirm_test.py
    python -m pandora.consolidation --train --verify
    python -m pandora.consolidation --verify

The direct checks cover exact fading, silence, reload, matching at the
expiry boundary, contradiction, different cues and partial confirmation.
For full twin regeneration also run

    python -m pandora.consolidation_trials motion --verify
    python -m pandora.consolidation_trials memory --verify
