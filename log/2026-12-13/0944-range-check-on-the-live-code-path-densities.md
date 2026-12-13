## 2026-12-13 09:44 — Range check on the live code path: densities, draws, float32


**Why.** The specialist exchange (LOG 2026-12-13 09:17) left one gap: the compiler's competence sweep replays one density-1 export (one CloudStrip draw, rng 0, float64), while the live toddler draws a fresh field adder per episode at density m ½x-3x in torch float32. On that live path (energy/results/toddler_replay_m1.json) plain RMSE does not rank the adders as the live body does, and the S 0.5 failures sit at ½x and 1x. A compiled board ships one draw at one density, so the check should say how much its verdict depends on which draw and density it got.

**Change.** `volumes/strip.py` export takes a draw seed (rng 0 stays the shipped export); `volumes/ranges.py` FastStrip takes a dtype; the sweep can run over densities x draws and report per density the median and spread of the error, and whether the proposal holds on most draws. Same exports, same arithmetic the compiled board runs.

**Test.** Traffic gains 1-3 (energy/results/toddler_traffic.npz, starts 900000-900003, g = 0). fsum_L1H3_s1/s2/s3; m 0.5, 1, 2, 3; 8 draws; float32; toddler scales S 0.25, 0.5, 1, 2 (x the recorded traffic, as `JOB=replay`). Live outcome per (gains, adder, m) at S 0.5 and 2 from the existing toddler_live_g*_a* files (16 starts x g 0/.5/1 = 48 per cell). Not blind: the live files exist; I have looked only at their totals and at g2a3 by density.

**Predictions** (before running):
1. At m 1 the multi-draw float32 sweep reproduces the live-path replay RMSE at S 0.5 on traffic g1 (s1 .0107, s2 .0102, s3 .0141) within 15%. If not, the export differs from the live field adder in more than the draw.
2. The shape survives every density: s2's error changes < 25% from S 0.5 to S 2 at each m; s1 and s3 drop ≥ 25% at m ½x and 1x.
3. Error at S 0.5 is largest at m ½x and falls with m for all three adders.
4. Across the 36 cells (9 pairs x 4 densities) at S 0.5, replay error and live recovery are rank-correlated, Spearman rho ≤ -0.5.
5. The proposal (s1, s3 yes; s2 no) is the same on ≥ 6 of 8 draws at each density.
Would change my mind: 1 off by more than 30% (the audit is not on the live path at all), or rho > -0.3 (replay error says little about live recovery per density).

### 09:51 Results

`python -m volumes.range_toddler draws` (volumes/results/range_toddler_draws.json): 3 adders x 4 densities x 8 draws x traffic gains 1-3 x S 0.25-2, float32, ~4 min. Live table from the 18 existing toddler_live files.

**The floor is a property of the placement draw, not of the checkpoint.** Ratio of error at S 2 to S 0.5 per draw, traffic g1 ("floor" = ratio ≤ .75, i.e. a bigger scale helps):

| adder | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| s1 floor draws | 6/8 | 6/8 | 2/8 | 1/8 |
| s2 floor draws | 3/8 | 0/8 | 0/8 | 0/8 |
| s3 floor draws | 7/8 | 6/8 | 7/8 | 7/8 |
| s1 live S 0.5 (of 144) | 98 | 102 | 131 | 135 |
| s2 live S 0.5 | 136 | 143 | 142 | 141 |
| s3 live S 0.5 | 89 | 70 | 120 | 117 |

The shipped s1 export (draw 0, 1x) has a floor, but s1 draws 1 and 5 at 1x are flat; at 2x and 3x s1 is mostly flat, and live s1 recovers there. Across these 12 adder x density cells the floor count ranks live recovery at S 0.5 with Spearman rho = -0.81; the median RMSE over draws only -0.28. **This statistic was chosen after seeing the table** (not predicted), so it is a lead, not a test.

Predictions:
1. ~ Partly. Median over draws at 1x, traffic g1, S 0.5: s1 .0106 (live path .0107), s2 .0120 (.0102, +18%), s3 .0103 (.0141, -27%). Same magnitude, not within 15%; the order of s2 and s3 flips. Per-draw spread is large (s1 at ½x: .0027 to .026), so 8 draws do not pin a median to 15%.
2. ✓ s2 flat at every density (ratios .65-1.0); s1 and s3 drop at ½x and 1x.
3. ✓ Error at S 0.5 is largest at ½x and falls with density for all three adders.
4. ~ rho = -0.44 over the 36 gains x adder x density cells (predicted ≤ -0.5; cancel RMSE -0.26). RMSE says little per cell; I was wrong to expect it to.
5. ~ Proposal stable on ≥ 6/8 draws in 11 of 12 cells; s2 at ½x is 5/8.

**Reading.** Two different questions. For a compiled board the shipped draw *is* the device, so the single-draw audit answers "does this board gain from a scale?". For a claim about a part (or a Python body that re-places it every episode) one draw is a sample of one, and the count over draws is the useful number. s3's floor survives re-placement at every density; s1's floor lives at low density only, which is where live s1 fails.

**Change.** `python -m volumes.ranges audit <board> --traffic f --draws N` adds, per strip part node, how many of N re-placements per density (½x-3x) gain from a bigger scale (within the school-max cap). `strip.export(id, m, draw=d)`: draw 0 is the shipped export (test). Warning only, as before.

Next: add these numbers to the range-audit pool lead (they bear on its "Unproven"); then the wave relay and the stretcher through the compiler.
