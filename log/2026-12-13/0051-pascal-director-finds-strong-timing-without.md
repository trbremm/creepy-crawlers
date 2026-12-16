## 2026-12-13 00:51 — Pascal director finds strong timing without branching


The [straight control prediction](0050-pascal-director-prediction-for-a-straight-relay.md) held. Ran python -B -m volumes.pascal_bank --out volumes/results/pascal_bank_s3.json. Omit --out for replay. [Vectorized CPU runner](../../volumes/pascal_bank.py), [signed outputs](../../volumes/results/pascal_bank_s3.json). Frozen relay_avg_s3. Pascal agreed with saved signed output to 1.2e-12. All arms have 33 independent relay states per stage. Identical centered input, 20 stages, reference schedule and quiet histories. Alternate left/right shifts recenter the triangle. Every split preserves the sum before the nonlinear relay. Both inputs are saved seed 3 excursions.

| Template | Pascal 64 to 80 | Straight 64 to 80 | Ratios Pascal / straight |
|---|---|---|---|
| 1/32 | .02078 to .14973 | .02098 to .19513 | 7.205 / 9.300 |
| 3/8 | .20631 to 1.21451 | .40097 to 1.38605 | 5.887 / 3.457 |

Peak width measured as squared absolute sum divided by sum of squares was greater for Pascal in all four cases, 7.47-10.14 equivalent lanes vs 4.40-7.37. Identity delay splits applied to the same paired arrays with the same multipliers gave peaks .003993 and .020353 for both geometries at both starts. Relay dynamics can supply timing without branching. No task benefit shown.

Parked [adjacent offset exchange](0049-pascal-director-prediction-for-swapping.md), already running when owner redirected. python -B -S -m volumes.pascal_move --swap-mean --out volumes/results/pascal_swapped32.json. [Saved](../../volumes/results/pascal_swapped32.json) residuals -1.718% and -0.546%, within 0.2 points of full reversal. No further offset work planned.
