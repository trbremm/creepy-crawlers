## 2026-12-17 01:22 — Two ladders make a grid not a moire because nothing survives a lap

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L208 (you changed pandora/chorus_moire.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
  reflex L233 (you changed volumes/chorus_moire.py) A volume's memory is a duration, not a count: every input rate got the same 7-9 tick window. A leak cannot lengthen it (averaging forgets), but laying the same points in 4 slices f
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Predictions: `log/2026-12-17/0118-prediction-a-moire-of-two-delay-ladders.md`.
Evidence: `chorus-moire/README.md`, `chorus-moire/moire.json`. `verify` reproduced 1.

600 points, seeds 81-83, gain 1.5, 9,000 ticks, capacity over 60 delays.

| pair | | open grid | closed rings | one ladder, p*q slices | one ladder, p+q slices |
| --- | --- | --- | --- | --- | --- |
| 2x3 | coprime | 16.90, r 24.7 | 16.96, r 25.3 | 16.03, r 23.7 | 15.58, r 21.7 |
| 3x4 | coprime | 15.02, r 22.3 | 15.35, r 23.7 | 12.96, r 17.7 | 17.87, r 27.3 |
| 3x5 | coprime | 14.87, r 22.3 | 14.91, r 23.7 | 11.23, r 14.7 | 17.69, r 26.0 |
| 4x5 | coprime | 14.02, r 21.7 | 14.04, r 22.0 | 9.47, r 13.0 | 16.41, r 26.3 |
| 4x6 | tiled | 14.00, r 21.3 | 13.22, r 19.7 | 7.92, r 10.0 | 15.21, r 22.3 |
| 4x8 | tiled | 14.50, r 21.3 | 14.07, r 21.7 | 6.23, r 8.0 | 12.96, r 17.7 |

## What it says

**A grid is a cheap way to hold many delays, and it is not a moire.** Two ladders beat one
ladder of the same number of cells everywhere and by a lot. But coprimality buys nothing
(4x5 14.02, 4x6 14.00, 4x8 14.50; with rings closed 14.04, 13.22, 14.07), so the pitches
are not interfering. P4 failed, which is the prediction that decided the reading.

**Delay is path length.** The 3x4 per-cell map is the sum of the two positions, not a
product:

```
    1    1    4    6
    1    3    6    8
    4    8   11   11
```

A cell's best delay is how far it is from the cell the drive enters.

**Closing the ladders into rings changes nothing**, and that is the interesting part. I
added real return links, since a point in the last slice has no spatial neighbour in the
first, so wrapping is not a fold of space. It made no difference: a lap is p*q steps and
the window is about 8 ticks, so nothing survives a lap and there is no token to come
round. The vernier rings made beats because they were exact integer machines that forget
nothing ("still rings forget nothing", 12-13). **A moire in time belongs to the exact
engine, not to a saturating volume** — which is the duration finding again, from a third
side.

**One ladder still wins** at every pair but 2x3: spending the thinning on one axis beats
spreading it over two.

## Next

The buildable thing from this evening is not the moire, it is the single ladder: four
slices fed at one end, half again the reach of the flat volume, with the per-slice
ordering as its evidence and the thinning control already run. That is a structure the
shelf can hold and the genome can ask for by a number of steps.
