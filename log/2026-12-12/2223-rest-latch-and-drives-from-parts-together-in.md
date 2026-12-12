## 2026-12-12 22:23 — Rest latch and drives from parts together in the meadow


Thread "Replace handwritten parts with trained ones", target 2 (hunger and fatigue drives). PR 201 is merged (rest latch comparators lead, log 2134).

**Where the drives stand.** `DRIVES=chain` (decide/integrator.py, PR 92) already counts hunger and fatigue with the two-way chain part. What is still written by hand is the **spike makers**. Each one accumulates a rate (clock, 'ate' sense, effort speed², resting) and fires one chain tick when half a tick is pending: a sigma-delta step, `q >= .5 -> up, q <= -.5 -> down, q -= tick`. The rates copy the meadow's constants, as a sense tuned to its body.

**First test (integration, no training).** Do the drives and the latch from parts work *together*? That is the board the 28 decision parts would see if their `held`, `hunger` and `fatigue` came from parts. Run: `DRIVES=chain LATCHES=bit,cmp:compare_g4_avg_s{k} MS=1,2,3 SEED=1|2|3 TAG=_chain python decide/latch_eval.py`. The worlds are the same as log 2134 (9000–9255), so the scaffold-drive rows there are the baseline. Two boards: hand selector and dial.

**Prediction.** Chain + trained comparators lands within ±0.4 points of chain + bit. Against the body-number drives (log 2134), it lands within the −0.13 found on 12-09 plus noise. **What would change my mind:** if the two counted pieces together lose more than either alone (> 0.5 points), the comparator is sensitive to the counter's steps. The count moves in 1/16 jumps, so fatigue near .75 may flicker across the threshold, and the bit ignores only |c| ≤ .15.

**Next after this.** The spike maker is two operations: a fractional accumulator and a threshold. The threshold is the compare part. The accumulator is the open question. Candidates: a finer two-way chain, or a relay ring whose turning speed follows the rate and that fires once per lap (a voltage-controlled oscillator). This needs a design entry before any school.

### Result (22:45)

Raw: `decide/results/latch_eval_s<k>_chain.json`. In that run the paired `d_points` column is against the cmp arm itself (a bug in my reference index; `LATCHES[1]` was cmp here). It reads 0, so ignore it. The script now pairs against the `bit` arm. Differences below are of means over the same 256 worlds; the paired sem per cell is about 0.45, from log 2134.

| board | chain + trained comparators minus chain + bit, 9 cells (seeds 1–3 × 1x/2x/3x) | mean |
|---|---|---|
| hand selector | −0.23, +0.07, +0.37, −0.60, +0.17, +0.33, −0.03, +0.03, −0.01 | **+0.01** |
| choice dial | −0.62, +0.86, +0.68, +0.13, +0.93, +0.46, −0.20, −0.08, +0.05 | **+0.24** |

Against the body-number drives with the bit (log 2134 rows, same worlds), counted drives plus trained comparators average +0.08 (hand) and −0.26 (dial). Exhausted time is 3.2–17 s, nowhere near the no-latch control's 20–32 s.

**Reading.** As predicted, the comparator is not upset by the counter's 1/16 steps. With counted drives *and* the trained comparators, all three of the 28 decision parts' hand inputs (`hunger`, `fatigue`, `held`) come from shelf parts at 1x–3x, with no loss beyond noise. What remains by hand on that path:
- the spike makers (rate → ticks, with the meadow's rate constants),
- the latch thresholds .75 and .15 as wiring constants,
- the 3-tick power-on reset.

Evidence level: live body, 3 part seeds × 3 densities × 256 fresh worlds × 2 boards. It is not paired per world in this run.
