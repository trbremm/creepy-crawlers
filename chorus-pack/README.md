# How many streams fit in one volume?

Owner 2026-12-17 00:33 Amsterdam: "We could create overlapping streams. My dream of
packing harmonics might be something else", then "yes".

    python -m pandora grow "yes" --body Frankenbolt --test chorus_pack --out chorus-pack
    python -m pandora verify chorus-pack

600 points, gain 1.5, seeds 41-43 an arm, 9,000 ticks, matched total drive. Capacity is
the sum of r^2 over delays 1 to 30 per stream, from a reader fitted on a different run.

| arm | K=1 | K=2 | K=3 | K=4 | K=6 |
| --- | --- | --- | --- | --- | --- |
| overlap | 12.01 | 18.26 | 23.11 | 27.58 | 35.49 |
| segregated | 11.95 | 17.33 | 20.62 | 23.56 | 27.67 |
| grown | 11.64 | 17.02 | 21.59 | 26.12 | 34.03 |

Per stream, dividing those by K:

| arm | K=1 | K=2 | K=3 | K=4 | K=6 |
| --- | --- | --- | --- | --- | --- |
| overlap | 12.01 | 9.13 | 7.70 | 6.90 | 5.91 |
| segregated | 11.95 | 8.67 | 6.87 | 5.89 | 4.61 |
| grown | 11.64 | 8.51 | 7.20 | 6.53 | 5.67 |

## What it shows

- **There is no one budget.** Total capacity grows with the number of streams, 12.0 at
  one to 35.5 at six. The ~9-bit horizon of the harmonics run is not a quantity the
  streams divide. P1 of the prediction entry failed upward, which is the good direction.
- **Superposing beats separating, at every count,** and the gap widens: 35.5 against
  27.7 at six streams. Giving each stream its own region costs points without buying
  separation. P3 (a crossing somewhere between 2 and 6) does not happen.
- A volume grown by its own echo (`grown`) tracks `overlap` and never beats it (34.0 at
  six), as predicted: the growth rule has no sense of the input. P4 held.
- Each stream still costs: per stream 12.0, 9.1, 7.7, 6.9, 5.9. The cost is sublinear,
  which is what makes packing work at all.

See `chorus-levels/README.md` for what the streams' *rates* do, which is where this
result gets its explanation.
