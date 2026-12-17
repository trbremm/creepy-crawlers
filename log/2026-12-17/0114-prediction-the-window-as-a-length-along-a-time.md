## 2026-12-17 01:14 — Prediction: the window as a length along a time axis


Owner 2026-12-17 01:03 Amsterdam: "Also explore that in the time arrow of the
hypervolume." Tonight's finding is that a volume's memory is a duration of about 8
ticks whatever the input's rate, and that a leak cannot lengthen it. The vernier line
treats time as a dimension of the volume. If memory is a duration, then in a volume
with a time axis the window should be a **length along that axis**, and lengthening the
axis should lengthen the memory. That would be a mechanism, not a tuning.

## The test

A layered cloud: `S` slices of `n/S` points each, a slice standing for one step along
the time axis. Links go **forward only** between neighbouring slices, plus the ordinary
neighbour links inside a slice. The drive enters slice 0 alone. Nothing but the slice
index distinguishes the points, and the forward-only links are valves in the sense of
the earlier run: no loop crosses a slice boundary.

Arms, all at matched total drive and the same total points (600):

- `arrow` S slices, forward only, drive at slice 0.
- `loop` the same wiring with the backward links restored (the control that asks whether
  the arrow matters or only the layering).
- `flat` S = 1, today's volume, as the baseline.
- `arrow_wide` the same S but the drive enters every slice, so the slices cannot act as
  a delay line (the control for "is the memory the axis, or just the input's position?").

S = 1, 4, 8, 16. Capacity is the sum of r^2 over 30 delays, read from all points, and
also per slice, so we can see where in the axis a given delay lives.

## Predictions

- **P1** `arrow`'s capacity grows with S, and at S = 16 beats `flat` by more than its
  spread. Confidence: medium-high. Each slice should hold a delayed copy.
- **P2** The delay a slice is best at rises with the slice index: slice s is best at
  about delay s. Confidence: medium-high, and this is the real claim, because it says the
  memory is laid out along the axis rather than merely bigger.
- **P3** `loop` is worse than `arrow` at the same S. Confidence: medium. A backward link
  lets a slice's state return and smear the delay line.
- **P4** `arrow_wide` loses P2: no slice is specialised for a delay. Confidence: high;
  it is close to a definition.
- **P5** The recoverable extent in slices is larger than 8, i.e. the axis buys memory the
  tick window does not give. Confidence: medium. If it fails, the window is a property of
  the tissue however it is laid out, and the time arrow is a picture rather than a
  mechanism.

What would change my mind: P1 and P2 both failing means a time axis is just a sparser
volume, and tonight's duration is a hard ceiling rather than a consequence of the wiring.

## How to replay

    python -m pandora grow "Also explore that in the time arrow of the hypervolume" --body Frankenbolt --test chorus_arrow --out chorus-arrow
    python -m pandora verify chorus-arrow
