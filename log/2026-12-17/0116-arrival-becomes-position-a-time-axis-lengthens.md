## 2026-12-17 01:16 — Arrival becomes position a time axis lengthens the memory a leak could not

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L208 (you changed pandora/chorus_arrow.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
  reflex L233 (you changed volumes/chorus_arrow.py) A volume's memory is a duration, not a count: every input rate got the same 7-9 tick window, and no gain scheme beat one steady gain (16.7-17.1 of 40 at 1k-16k). Streams pack: 12 t
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Predictions: `log/2026-12-17/0114-prediction-the-window-as-a-length-along-a-time.md`.
Evidence: `chorus-arrow/README.md`, `chorus-arrow/arrow.json`. `verify` reproduced 3.

Same 600 points, same links, same gain as every other chorus run; the only change is
that the cloud is cut into `S` slices along one axis, the drive enters slice 0, and
between slices the links go forward only. Seeds 71-73, 9,000 ticks.

| arm | slices | capacity | reach, in delays | best delay per slice (seed 71) |
| --- | --- | --- | --- | --- |
| flat | 1 | 13.06 +- 0.09 | 17.3 | 1 |
| arrow | 4 | 17.25 +- 0.96 | 26.3 | 1, 1, 4, 8 |
| arrow | 8 | 15.69 +- 1.95 | 22.3 | 1, 1, 3, 4, 5, 8, 9, 12 |
| arrow | 16 | 10.84 +- 1.45 | 14.7 | 1, 1, 2, 3, 4, 5, 6, 8, 10, 11, 12, 17, ... |
| loop | 4 | 16.60 +- 1.13 | 26.7 | 1, 1, 4, 9 |
| loop | 8 | 16.14 +- 1.84 | 24.7 | 1, 1, 3, 4, 7, 8, 11, 15 |
| arrow_wide | 4 | 12.72 +- 0.09 | 16.3 | 1, 1, 1, 1 |
| arrow_wide | 8 | 11.53 +- 0.52 | 14.3 | 1 at every slice |

## What it says

**The window is a length along the axis.** Four slices reach 26 delays where the flat
volume reaches 17, and score 17.25 against 13.06 — from a rearrangement, with nothing
added. Sixteen slices collapse (10.84): too few points a slice, so there is an optimum.

**Delay is position.** The delay a slice is best at rises monotonically along the axis.
The slices are not more memory; they are memory laid out, and where a point sits says
which moment it holds. That is P2, the claim that makes this a mechanism rather than a
number, and it held at every S.

**The arrow is not what does it.** Restoring the backward links scores the same (16.60
against 17.25 at four slices), so P3 failed: being one-way is not the point. Being *fed
at one end* is: when the drive enters every slice, every slice is best at delay 1 and the
total falls below the flat volume. The gradient of arrival is the whole mechanism.

## The thinning control, run before publishing

| seed | links kept | arrow, 4 slices | flat thinned to the same links | flat |
| --- | --- | --- | --- | --- |
| 71 | 6396 of 7200 | 17.34, reach 29 | 12.63, reach 16 | 13.04, reach 17 |
| 72 | 6458 of 7200 | 16.03, reach 23 | 12.88, reach 17 | 12.96, reach 17 |
| 73 | 6422 of 7200 | 18.39, reach 27 | 12.76, reach 17 | 13.18, reach 18 |

At the same link count the flat volume scores a little below the untouched one and
reaches no further, in 3 of 3 seeds. The gain is the layout, not the 11% of links the
slicing deletes. This was the one control the pool item named as the way to reframe the
claim, and it does not reframe it.

## Read against tonight's other answer

`chorus-slow/README.md` found that a leak cannot lengthen the memory, because averaging
cannot keep two events apart. This finds that a time axis can, because arrival becomes
position. Slower tissue fails; a longer volume works. Both measured, 3 seeds each, same
night, opposite directions.

For the genome word `needs[].patience_ticks` this is the mechanism to aim at: the card
says how long, and the body grows that many steps of axis. It is also what the vernier
rings were saying in another vocabulary, since a re-entry is a time axis bent into a
circle — which is why the designer already folds patience into two ring pitches.

## Next

- How many points a slice does a slice need? The collapse at S=16 says the two are traded
  off; the curve of (points a slice) against (delays held) is one run.
- Does a slice hold a *pulsed* slow level, the thing the leak could not? The arrow was
  tested on a one-tick stream only.
- The hypervolume proper: slices along two axes, one space and one time, which is where
  the owner's question came from.
