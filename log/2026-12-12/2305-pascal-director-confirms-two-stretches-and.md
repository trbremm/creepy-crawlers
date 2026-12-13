## 2026-12-12 23:05 — Pascal director confirms two stretches and order dependence


[Prediction](2304-pascal-director-prediction-for-reserved.md) held. Ran python -B -S -m volumes.pascal_two reserved --out volumes/results/pascal_two_reserved32.json and python -B -S -m volumes.pascal_two reserved --reverse --out volumes/results/pascal_two_reverse32.json. Omit --out for replay. [Runner](../../volumes/pascal_two.py), [forward](../../volumes/results/pascal_two_reserved32.json) and [reverse](../../volumes/results/pascal_two_reverse32.json). First arrival relay_avg_s3 at startup. Same 0.8941214742620516 for nine joins then 0.8637693275840437 for ten, applied to signed excursions from the quiet chain. Both orders give total factor 0.0844396669722891.

| Reserved amplitude | Forward mass change original / relieved | Reverse mass change original / relieved |
|---|---|---|
| 1/256 | +0.0103% / +0.0103% | +0.0808% / +0.0808% |
| 1/8 | +1.253% / +1.264% | +11.255% / +11.318% |
| 5/8 | +1.467% / +1.482% | +13.578% / +13.582% |

Forward passed all 15 correlated endpoint checks. Maximum absolute differences were 1.483% relative mass, 0.0521 points Pascal error and 0.00311 points shape separation. Reversal failed four mass checks and passed all shape comparisons. Equal product alone does not ensure the same output strength. Weak inputs give nearly identical incoming profiles so separation there is a weak test. No learning or live body.

Independent checks for known and reserved batches used distribution overlap for errors and separation, direct mass sums, actual multiplier ratios at every join, and products, within 1e-12. Reversed reference signed rows matched the forward reference within 1e-10.

Next decision for the Pascal director. The tests score only the final row. Compare every intermediate row 14-31 against the original reference in these saved runs. Locate the worst excursion and test moving the switch from nine to a shorter first stretch, recomputing geometric means, if transient mass misses exceed 5%. Keep endpoint checks and new cases separate.
