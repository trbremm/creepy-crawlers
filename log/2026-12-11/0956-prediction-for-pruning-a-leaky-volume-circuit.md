## 2026-12-11 09:56 — Prediction for pruning a leaky volume circuit

Build a circuit from two copies of the 1× seed-1 shelf arrow adder and two
deliberate split paths. Average the two sum arrows. Add 0.3 times the split to
that mean and expose a second copy of the split at a monitor port. Neither
split path is needed for the sum. The two adders are redundant individually,
but removing both should violate the sum contract.

Use the 81 held-input probes from the [first check](0951-prediction-for-the-arrow-adder-information.md).
Measure joint and per-port split leakage at width 0.0625 after 32 ticks.
Choose cuts that preserve the sum contract on every probe (largest component
error ≤ 0.09 and zero intended-sum information lost at the sum port). Rank
eligible cuts by measured joint leak reduction and allow equal-leak cuts to
remove redundancy. Recompute after each accepted cut. A second 81-pair grid
with sums from [-0.1875, 0, 0.1875] and splits from [-0.15625, 0, 0.15625]
checks the selected circuit without steering the cuts.

I expect both split paths and one adder to be removed, with zero detectable
leakage on the compilation grid. The held-out grid should still preserve the
sum and show a reduction in leakage. Any residual there could come from the
surviving trained adder crossing a quantization boundary.
