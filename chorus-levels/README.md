# Does one volume hold several levels at once?

Owner 2026-12-17 00:43 Amsterdam: "really go deep into this, the brain thinking at
different levels is my philosopher's stone".

    python -m pandora grow "really go deep into this" --body Frankenbolt --test chorus_levels --out chorus-levels
    python -m pandora verify chorus-levels

A level is a rate: stream i changes every 2^i ticks, all superposed over every point.
600 points, gain 1.5, seeds 51-53 an arm, 9,000 ticks. Every arm drives the volume
equally hard: the ports are divided by the realized drive's own standard deviation, so
a correlated hierarchy is not simply louder. Capacity is read two ways, in a level's own
steps and over the same number of ticks for every level.

## The finding: memory is a duration

In the `levels` arm, a level's capacity in its own steps halves whenever its rate halves,
so capacity times period is flat:

| period | 1 | 2 | 4 | 8 | 16 |
| --- | --- | --- | --- | --- | --- |
| capacity in own steps | 7.06 | 3.45 | 1.62 | 0.74 | 0.33 |
| times period | 7.06 | 6.90 | 6.47 | 5.95 | 5.33 |

The same at L=2 (9.05, 9.30), L=3 (7.96, 8.14, 7.62) and L=4 (7.36, 7.38, 6.85, 6.48).
Each level's own curve falls under half of its first point after 8, 10, 12 and 16 ticks
for periods 1, 2, 4 and 8: a little longer for a slow level, because its bit is held in
the drive longer, but nowhere near proportional.

**Every level gets the same window of about 7 to 9 ticks, whatever its rate.** The fast
level remembers 8 of its own steps; a level sixteen times slower remembers half of one.
Slow things are not expensive to hold; they are given exactly as much past as everything
else, which for them is almost none. The horizon of the harmonics run was never a number
of bits. It is a duration.

The consequence for a hierarchy: slower *input* into one tissue buys nothing. Levels that
look further back need slower *tissue*.

## The held-input confound, tested

A slow level's bit is held in the drive between its steps, so the volume might be reading
a present input rather than remembering a past one. Driving each level as a single-tick
pulse instead (scaled by sqrt(period), same energy a step), means of seeds 51-53:

| period | 1 | 2 | 4 | 8 | 16 |
| --- | --- | --- | --- | --- | --- |
| capacity x period, held | 7.08 | 6.94 | 6.52 | 6.04 | 5.32 |
| capacity x period, pulsed | 7.09 | 6.54 | 5.39 | 3.12 | 0.22 |

The confound is real past period 4 and it sharpens the finding. With a pulse a slow level
keeps nothing (0.42 at period 8, 0.01 at period 16): one of its own steps is already
outside the window. The held version survives because the input re-presents the bit. So
the window is about 8 ticks, full stop, and within periods 1 to 4 the flatness holds
either way. `log/2026-12-17/0049-the-volumes-memory-is-a-duration-not-a-number.md`.

## Totals by arm

Summed over the levels, in a level's own steps:

| arm | L=2 | L=3 | L=4 | L=5 |
| --- | --- | --- | --- | --- |
| levels | 13.70 | 13.94 | 13.57 | 13.21 |
| equal | 17.81 | 23.01 | 27.60 | 32.03 |
| slow_only | 9.82 | 6.30 | 3.60 | 2.02 |
| nested | 16.46 | 17.92 | 19.08 | 19.51 |
| scramble | 14.07 | 15.19 | 16.04 | 16.60 |

Over the same number of ticks for every level:

| arm | L=2 | L=3 | L=4 | L=5 |
| --- | --- | --- | --- | --- |
| levels | 18.88 | 25.74 | 33.66 | 44.06 |
| equal | 17.81 | 23.01 | 27.60 | 32.03 |
| slow_only | 20.63 | 29.63 | 42.80 | 63.89 |
| nested | 22.38 | 31.07 | 39.32 | 39.68 |
| scramble | 19.20 | 26.58 | 32.97 | 33.45 |

Per level at L=4 (own steps, then ticks):

| arm | own steps | ticks |
| --- | --- | --- |
| levels | 7.4, 3.7, 1.7, 0.8 | 7.4, 7.9, 8.4, 10.0 |
| equal | 6.8, 6.9, 6.8, 7.0 | 6.8, 6.9, 6.8, 7.0 |
| slow_only | 0.9, 0.9, 0.9, 0.9 | 10.6, 10.4, 10.8, 11.0 |
| nested | 11.0, 5.5, 2.1, 0.5 | 11.0, 11.4, 9.8, 7.1 |
| scramble | 9.4, 4.6, 1.7, 0.3 | 9.4, 9.7, 8.1, 5.7 |

## What it shows

- **A hierarchy pays the fast level, and the control says how much.** At L=4 the fast
  level reaches 11.0 in `nested` (each slow level the majority of the one below) against
  7.4 in `levels` (independent streams). `scramble`, which keeps every level's own
  statistics and destroys only its alignment with the fast level, gets 9.4. So of the 3.6
  gain about 2.0 is a smoother signal and 1.6 is the alignment. That 1.6 is what the
  hierarchy earns. P5 held, and it was the prediction I had least confidence in.
- **The hierarchy saturates.** `nested` stops gaining past four levels (39.3 then 39.7
  over ticks) where `equal` keeps climbing, because the levels are one signal seen several
  ways and the volume need not store it twice. P4 held.
- **The two yardsticks disagree, and both are true.** `slow_only` is the worst arm in a
  level's own steps (2.0 at L=5) and the best over ticks (63.9), because a slow stream is
  easy to hold over a fixed window and impossible to hold many steps of. Reporting one
  alone would have decided the question by the measure. P1 and P2 are answered "it
  depends, and here is on what".

## Predictions

Entry `log/2026-12-17/0044-prediction-does-a-volume-hold-several-levels-at.md`, with two
amendments written before the run: the loaded yardstick and the louder drive.
