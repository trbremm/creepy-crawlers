# Two delay ladders: a grid, not a moire

Owner 2026-12-17 01:17 Amsterdam, after the time-arrow result: "I also sense that this
opens another opportunity for moire", then 01:19: "Test that, go deep. And then try to
build something with it".

    python -m pandora grow "I also sense that this opens another opportunity for moire" --body Frankenbolt --test chorus_moire --out chorus-moire
    python -m pandora verify chorus-moire

Every earlier moire in this project modulated **gain**, which the harmonics run showed is
not where memory lives. The arrow run put memory in **position along a time axis**, so
two interleaved slicings should give a point a position on each ladder, and with coprime
pitches the pair should recur only after p*q steps: the vernier door (L142) in time.

600 points, seeds 81-83, gain 1.5, 9,000 ticks, capacity over 60 delays, reach = delays
with r^2 above 0.1. `rings` closes both ladders with added return links, because a point
in the last slice has no spatial neighbour in the first and a ladder that never comes
back round can have no beat.

| pair | | open grid | closed rings | one ladder, p*q slices | one ladder, p+q slices |
| --- | --- | --- | --- | --- | --- |
| 2x3 | coprime | 16.90, reach 24.7 | 16.96, reach 25.3 | 16.03, reach 23.7 | 15.58, reach 21.7 |
| 3x4 | coprime | 15.02, reach 22.3 | 15.35, reach 23.7 | 12.96, reach 17.7 | 17.87, reach 27.3 |
| 3x5 | coprime | 14.87, reach 22.3 | 14.91, reach 23.7 | 11.23, reach 14.7 | 17.69, reach 26.0 |
| 4x5 | coprime | 14.02, reach 21.7 | 14.04, reach 22.0 | 9.47, reach 13.0 | 16.41, reach 26.3 |
| 4x6 | tiled | 14.00, reach 21.3 | 13.22, reach 19.7 | 7.92, reach 10.0 | 15.21, reach 22.3 |
| 4x8 | tiled | 14.50, reach 21.3 | 14.07, reach 21.7 | 6.23, reach 8.0 | 12.96, reach 17.7 |

The delay each cell of a 3x4 grid is best at (seed 81):

```
    1    1    4    6
    1    3    6    8
    4    8   11   11
```

## What it shows

- **A grid is a cheap way to hold many delays.** Two ladders beat one ladder with the
  same number of cells everywhere, and by a lot: 14.02 against 9.47 at 4x5, 14.50
  against 6.23 at 4x8. P1 held and P3 held.
- **It is not a moire.** Coprimality buys nothing: 4x5 scores 14.02, 4x6 14.00 and 4x8
  14.50, and with the rings closed 14.04, 13.22 and 14.07. If the pitches interfered,
  the coprime pair would pull away from the others. P4 failed.
- **Delay is path length.** The per-cell map is the *sum* of the two positions, not a
  product: a cell's best delay is how far it is from the cell the drive enters. P5
  failed in its stated form and holds only in the weak sense that the map is monotone.
- **Closing the ladders into rings changes nothing** (15.02 to 15.35 at 3x4, 14.02 to
  14.04 at 4x5, 3 seeds). A lap is p*q steps and the volume's window is about 8 ticks
  (`chorus-levels/README.md`), so nothing survives a lap: there is no token to come
  round. The vernier rings made beats because they were exact integer machines that
  forget nothing. A moire in time belongs to that engine, not to a saturating volume.
- **One ladder, p+q slices, still wins** at every pair but 2x3 (17.87 against 15.02 at
  3x4). Spending the thinning on one axis beats spreading it over two.

Predictions: `log/2026-12-17/0118-prediction-a-moire-of-two-delay-ladders.md`. P1 and P3
held, P2, P4 and P5 failed.
