# How far apart must two taps be?

Refs #440, lab 218, codex:mozart440. Prediction before replay on
c1da37ff5e92fb0e43663fd47522d0f878086cde. Lookup L13 and Oppenheimer
point to the [six-slice stretcher](../2026-12-13/0231-event-stretcher-and-meal-burst-from-shelf-parts.md).
Reuse its fixed relay and compare. L25 motivates half density.
I predict gaps under four ticks can share one write while satisfying
both catch windows. Expect distinct writes by eight ticks. Failure at
eight or no short-gap loss would change my mind. Intervene on spacing
with identical impulses, then check frozen tap-ear impulses against
handwritten detection and the rhythm fly's own rising-edge input.

## One write can pass two windows

On the isolated shelf input, send unit impulses at ticks 12 and 15.
All twelve draws produce one high run starting at tick 15. Both original
eight-tick windows count a catch because each sees at least two samples
at or above 0.7. A single impulse gives [15,17) in every draw. At gap
four, seed 11 at 1x produces exactly that same interval, yet both
windows still pass. This case loses a write without lengthening the first.
Do not infer physical fusion from a single output run.

Count a write as a contiguous run of at least two samples at or above
0.7. Require exactly one per input in order, starting zero through six
ticks later. Sweep gaps 1 through 16. The smallest gap with success there
and at every larger tested gap was five at 1x, 2x and 3x for all three
draws. At half density seeds 11, 29 and 47 needed five, four and six.
Empty input gave no writes. This is a thresholded readout result.

## Fixed sensor replay

Use the frozen easy and hard 5000-step ears at 16 points, seeds 11, 29
and 47. Replay the same twelve fresh simulated BOLT worlds per seed at
each difficulty endpoint and each scheduled gap (120, 180, 240, 320,
480, 640, 960 ms), plus quiet controls. Hold the random stream fixed
across gaps. Feed unit impulses at pulses_from_prob detections, including
its 120 ms refractory rule. Vary only the downstream stretcher density.
Reported spacing is in received samples, after jitter and dropped reports.

Of 1008 pair presentations per density, 553 had exactly two correct
ear detections under tapear.pulse_score. Conditioning on those separates
downstream loss from upstream error. These are paired replays across
arms and densities. The denominator does not count independent worlds.

| Detected gap | Pairs | Distinct at 0.5x | Distinct at each of 1x, 2x, 3x |
|---|---:|---:|---:|
| 1 to 3 | 49 | 0 | 0 |
| 4 | 13 | 6 | 0 |
| 5 | 18 | 11 | 18 |
| 6 or more | 473 | 473 | 473 |

At each density from 1x to 3x all 62 short pairs passed both catch
windows but produced one write each. Across all pair presentations the
original catch metric gave 1499, 1511, 1511, 1510 of 1517 detected inputs
in density order. All 102557 away samples per density were at most 0.15
after excluding startup and the original neighbourhood of each detection.
This quiet measure cannot penalize false ear inputs.

Correct pairs under the original physical-time scorer, 252 per row.
Hand uses handwritten_pulses on raw accelerometer samples. Ear uses
the frozen detector. Stretch uses run start time without backdating.
All densities agreed. Quiet columns count trials with no output out of 36.

| School / sensor | Hand | Ear | Stretch | Quiet hand / ear / stretch |
|---|---:|---:|---:|---|
| Easy / easy | 201 | 232 | 232 | 36 / 36 / 36 |
| Hard / easy | 201 | 187 | 187 | 36 / 36 / 36 |
| Easy / hard | 31 | 15 | 0 | 35 / 36 / 36 |
| Hard / hard | 31 | 119 | 0 | 35 / 34 / 34 |

Three samples of isolated latency cost about 300 ms on the hard sensor,
beyond its roughly 200 ms allowance. Even an optimistic start timestamp
requires a later sample to confirm the run. Keep the original onset
for timing. I would reject direct substitution on the slow sensor.

At the fly cadence port, use the arena's one-tick rising edges at 1 ms,
onset 60 ms, alternating and grouped 50/120 ms intervals, stop at 1 s.
All 24 streams preserved all twelve reference events, 288/288 catches
and 30240/30240 quiet samples. These are two repeated port fixtures.
No retina, cadence decision, tempo adaptation, physical BOLT or live
animal tested. The owning lines still decide adoption.

## Reproduce

Run from the root with CPU PyTorch (tested with 2.6.0).

    python -m library.tap_spacing
    python -m library.tap_spacing_report

[Assay](../../library/tap_spacing.py), [report](../../library/tap_spacing_report.py),
[raw counters and run intervals](../../library/results/tap-spacing.json). In the taps table
keys give ear school, sensor difficulty and scheduled milliseconds
(zero denotes quiet). Spacing keys group clean inputs by observed gap.
This [lead](../../debt/pool/2026-12-17-two-tap-catch-windows-can-share-one-stretched.md) needs independent replay.
