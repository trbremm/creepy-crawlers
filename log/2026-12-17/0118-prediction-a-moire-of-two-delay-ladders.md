## 2026-12-17 01:18 — Prediction: a moire of two delay ladders

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L58 Below 1x, fineness (state beyond ring harmonics 0-3) predicts which parts lose better than linearity. A sparse sample settling its own links offline to match its 1x self rescues 10 of 12 losing pa
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 2026-12-17 01:17 Amsterdam, after the time-arrow result: "I also sense that this
opens another opportunity for moire".

## Why here and not before

Every moiré this project tried modulated **gain**, and the harmonics run showed gain is
not where memory lives: one steady value beat twelve schemes. The arrow run says memory
lives in **position along a time axis**: the delay a point is best at is where it sits,
and feeding the volume at one end is the whole mechanism.

Two interleaved slicings with coprime pitches would give a point a position on each
ladder. The pair repeats only after `p * q` steps, so `p + q` slices' worth of thinning
could cover `p * q` of past. That is the vernier door (L142) in the time axis rather than
in a ring, and it is the first job in this line that a steady anything cannot do.

It would also explain the arrow's collapse at 16 slices: one long ladder spends every
point on one axis and leaves each slice too thin to hold anything.

## The test

A point's slice index on ladder A is a band of the x coordinate (pitch p), on ladder B a
band of y (pitch q). Links are kept inside a cell and between cells that step forward on
either ladder. The drive enters the cell (0, 0) alone.

Arms, all 600 points, matched drive, seeds 81-83, 9,000 ticks:

- `moire` coprime pairs (3, 4), (3, 5), (4, 5), (4, 7): p + q slices of thinning, p * q
  cells.
- `tiled` the same pairs but with p and q **not** coprime, (4, 6) and (4, 8), where the
  ladders line up and the pair cannot run the full product. The control that separates
  "two ladders" from "two *coprime* ladders".
- `single` one ladder of p * q slices and one of p + q, for the two ends of the trade.

Measured: capacity over 60 delays, the reach (delays above r^2 0.1), and for each cell
the delay it is best at, so that the (a, b) to delay map can be read off.

## Predictions

- **P1** `moire` reaches further than `single` at p + q slices. Confidence: high; it has
  more cells.
- **P2** `moire`'s reach goes as about `p * q`, not `p + q`. Confidence: medium. This is
  the claim. (3, 4) should reach about 12, (4, 7) about 28.
- **P3** `moire` beats `single` at p * q slices, because the long single ladder starves
  each slice. Confidence: medium-high; the arrow collapsed at 16.
- **P4** `tiled` (non-coprime) reaches about `max(p, q)` and clearly less than `moire`
  at the same number of cells. Confidence: medium. If it ties, the gain is two axes and
  not the interference, and this is not a moiré at all, just a grid.
- **P5** The best delay of cell (a, b) is a monotone function of a and b together, and
  the map is close to `a * q + b * p` modulo the product, which is what the vernier door
  predicts. Confidence: low, and it is the most interesting line of the run.

What would change my mind: P4 tying kills the moiré reading. P2 coming out as p + q means
the two ladders do not compose and the axis is simply longer.

## How to replay

    python -m pandora grow "I also sense that this opens another opportunity for moire" --body Frankenbolt --test chorus_moire --out chorus-moire
    python -m pandora verify chorus-moire
