# Is the memory window a length along a time axis?

Owner 2026-12-17 01:03 Amsterdam: "Also explore that in the time arrow of the
hypervolume."

    python -m pandora grow "Also explore that in the time arrow of the hypervolume" --body Frankenbolt --test chorus_arrow --out chorus-arrow
    python -m pandora verify chorus-arrow

The same 600 points, the same links and the same gain, cut into `S` slices along one
axis. The drive enters slice 0 alone; links are kept inside a slice and, between
slices, only forward (`arrow`) or both ways (`loop`). `arrow_wide` keeps the layout but
lets the drive enter every slice. Seeds 71-73, gain 1.5, 9,000 ticks. Capacity is the
sum of r^2 over 30 delays from a reader on every point; reach counts the delays whose
r^2 is above 0.1.

| arm | slices | capacity | reach, in delays | the delay each slice is best at |
| --- | --- | --- | --- | --- |
| flat | 1 | 13.06 +- 0.09 | 17.3 | 1 |
| arrow | 4 | 17.25 +- 0.96 | 26.3 | 1, 1, 4, 8 |
| arrow | 8 | 15.69 +- 1.95 | 22.3 | 1, 1, 3, 4, 5, 8, 9, 12 |
| arrow | 16 | 10.84 +- 1.45 | 14.7 | 1, 1, 2, 3, 4, 5, 6, 8, 10, 11, 12, 17, 10, 6, 11, 21 |
| loop | 4 | 16.60 +- 1.13 | 26.7 | 1, 1, 4, 9 |
| loop | 8 | 16.14 +- 1.84 | 24.7 | 1, 1, 3, 4, 7, 8, 11, 15 |
| loop | 16 | 11.34 +- 0.34 | 17.3 | 1, 1, 2, 3, 4, 5, 6, 9, 18, 26, 26, 19, 26, 6, 30, 17 |
| arrow_wide | 4 | 12.72 +- 0.09 | 16.3 | 1, 1, 1, 1 |
| arrow_wide | 8 | 11.53 +- 0.52 | 14.3 | 1, 1, 1, 1, 1, 1, 1, 1 |
| arrow_wide | 16 | 9.66 +- 0.73 | 12.0 | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 |

(the per-slice column is seed 71; the others agree in shape)

## The thinning control, run

Slicing deletes the links that would have crossed a boundary, so some of the gain could
be the thinning. A flat volume thinned at random to the same number of links, 3 seeds:

| seed | links kept | arrow, 4 slices | flat thinned to the same links | flat |
| --- | --- | --- | --- | --- |
| 71 | 6396 of 7200 | 17.34, reach 29 | 12.63, reach 16 | 13.04, reach 17 |
| 72 | 6458 of 7200 | 16.03, reach 23 | 12.88, reach 17 | 12.96, reach 17 |
| 73 | 6422 of 7200 | 18.39, reach 27 | 12.76, reach 17 | 13.18, reach 18 |

Thinning does nothing: at the same link count the flat volume scores a little *below* the
untouched one (12.63 to 12.88 against 12.96 to 13.18) and reaches no further. The whole
gain is the layout, in 3 of 3 seeds. The slicing removed only 11% of the links.

## What it shows

- **The window is a length along the axis.** Four slices reach 26 delays against the
  flat volume's 17, and score 17.25 against 13.06, from a rearrangement of the same
  points and links. Sixteen slices collapse to 10.84: too few points a slice to hold
  anything, so there is an optimum rather than a free lunch.
- **Delay is position.** The delay a slice is best at rises along the axis: 1, 1, 4, 8
  at four slices and 1, 1, 3, 4, 5, 8, 9, 12 at eight. The slices are not more memory,
  they are memory laid out. P2 held, and it is the claim that makes this a mechanism.
- **The arrow does not matter; the gradient of arrival does.** Restoring the backward
  links changes almost nothing (16.60 against 17.25 at four slices), so P3 failed. But
  letting the drive enter every slice makes every slice best at delay 1 and drops the
  total below the flat volume (12.72 at four slices). P4 held, as close to a definition
  as a control gets.
- Against `chorus-slow/README.md`: a leak cannot lengthen the memory because it averages;
  a time axis can, because arrival becomes position. Those are the two answers of the
  night and they point opposite ways.

Predictions: `log/2026-12-17/0114-prediction-the-window-as-a-length-along-a-time.md`.
P1, P2, P4, P5 held; P3 failed.
