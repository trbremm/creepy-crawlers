# Does slow tissue hold what the fast volume cannot?

Owner 2026-12-17 01:01 Amsterdam: "Genome first! The method above all, no more
scaffolding", choosing the tissue-speed genome word; 01:04: "Consider the concept of
seams to modulate that".

The word `needs[].patience_ticks` claims that evidence which must outlive the volume's
8-tick window needs slower tissue. The window was measured (`chorus-levels/README.md`);
the remedy was not. This measures it.

    python -m pandora grow "Genome first" --body Frankenbolt --test chorus_slow --out chorus-slow
    python -m pandora verify chorus-slow      # reproduced 4

One leak a point: `x' = (1 - a) x + a tanh(g W x + drive)`, `a = 1` being today's tissue.
Both levels are driven as single-tick pulses, because a held bit lets the input do the
remembering. 600 points, gain 1.5, seeds 61-63, 9,000 ticks, matched total drive.
Capacity is the sum of r^2 over 20 delays in each level's own steps, so 20 is the
ceiling for one level.

| leak | arm | fast level (every tick) | slow level (every 16 ticks) |
| --- | --- | --- | --- |
| 0.3 | fast | 10.19 +- 0.21 | 0.13 +- 0.04 |
| 0.3 | slow | 4.45 +- 0.11 | 0.54 +- 0.07 |
| 0.3 | mixed | 10.05 +- 0.32 | 0.38 +- 0.04 |
| 0.3 | mixed_shuffled | 8.92 +- 0.61 | 0.37 +- 0.10 |
| 0.05 | fast | 10.19 +- 0.21 | 0.13 +- 0.04 |
| 0.05 | slow | 1.61 +- 0.07 | 0.30 +- 0.02 |
| 0.05 | mixed | 8.92 +- 0.37 | 0.29 +- 0.02 |
| 0.05 | mixed_shuffled | 7.87 +- 0.71 | 0.56 +- 0.04 |

(`fast` has no leak, so its two rows are the same run.)

## What it shows

- **The remedy fails.** At its best, uniform slow tissue takes the 16-tick level from
  0.13 to 0.54 of 20, and pays more than half the fast level for it (10.19 to 4.45).
  Two regions keep the fast level and reach 0.38. Nothing here holds a pulsed level
  whose steps are 16 ticks apart. P3 of the prediction entry failed.
- **Being a region buys nothing.** `mixed_shuffled`, the same count of slow points
  scattered instead of gathered, matches `mixed` at leak 0.3 and beats it at 0.05. P4
  failed, in the direction that says slow tissue is not about places.
- **Why**: a leak is an integrator, not a memory. It averages its input, and averaging
  cannot keep two events apart, which is what a memory must do. Slower *points* are the
  wrong reading of "slower tissue".
- **What survives**: a ring that re-enters *delays* rather than averages, and a seam on
  it decides where the signal comes back (the owner's suggestion, and L142). The
  designer already folds `patience_ticks` into two coprime ring pitches whose re-entry
  is the asked number of ticks. That remedy is untested and is now the only candidate.

Predictions: `log/2026-12-17/0108-prediction-does-slow-tissue-hold-what-the-fast.md`.
The leak values were picked on one cloud and one seed before the run (0.3 and 0.05 of a
scan over 0.3, 0.1, 0.05, 0.02); the numbers above are fresh seeds.
