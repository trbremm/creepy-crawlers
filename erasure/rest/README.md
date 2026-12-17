# Learning when to rest

The default meadow latch loads [three fitted values](readout.json) on
reset. Its inputs are current fatigue and the previous activity of the
rest port. The frozen comparator still has to produce both arrows every
tick. The original hysteresis teacher is available with `LATCH=hand` and
the original supplied gain with `LATCH=feedback:compare_g4_avg_s2`.

## Rebuild and challenge

From the repository root with the usual meadow dependencies, run

```sh
python -m erasure.rest.school
python -m unittest erasure.rest.test_school erasure.fatigue.test_default
python -m erasure.rest.probe
python -m erasure.rest.live hand
python -m erasure.rest.live dial
```

The school observes 32 low-start and 32 high-start transitions. Every
trial starts by conditioning the teacher on zero or full fatigue. It
bisects the remaining interval after each reply. For each initial state
the midpoint between the largest negative and smallest positive example
minimizes the worst possible error under the assumed monotone boundary.
Training rounds to the input precision of the cell.

For each example requiring a write, multiply the change in held by the
difference between the two arrow readings. This signed margin must be
positive to write in the intended direction. For a one-tick write,
gain times margin must reach one. Fit the smallest integer satisfying
all positive margins across the four densities. Count the other examples
separately. A larger multiplier cannot fix a missing or reversed signal.

Try changing the two training levels in `test_from_labels_only`. The
same fatigue can now switch the new latch and leave the old one alone.
Halving the arrows tests the gain independently. Contradictory labels
with overlapping classes should prevent fitting.

[The precision probe](probe.json) records exact activity for the first 32
float32 inputs above the upper crossing and below the lower crossing.
Index zero means one float32 step away. [Hand](hand.json) and
[dial](dial.json) compare the teacher, the fitted readout and a cut
returning zero in the same live batch. Each body receives its own next
observation. Counts include the entire fixed horizon, including ticks
after death.

Only the two levels and multiplier were taught here. The labels come
from the old rule. Zero birth, two conditioning histories, monotonicity,
mirrored comparisons, timing, feedback, clipping and the downstream
selector remain supplied. This is offline imitation. It does not show
the bug discovering a preference through experience.
