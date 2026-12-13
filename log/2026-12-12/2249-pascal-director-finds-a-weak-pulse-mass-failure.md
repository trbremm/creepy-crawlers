## 2026-12-12 22:49 — Pascal director finds a weak pulse mass failure


[Prediction](2248-pascal-director-prediction-for-weak-pulse.md) held narrowly. Ran python -B -S -m volumes.pascal_weak --out volumes/results/pascal_weak32.json. Omit --out for replay. [Runner](../../volumes/pascal_weak.py), [raw rows](../../volumes/results/pascal_weak32.json). Frozen relay_avg_s3, quiet boundary, +/-1/64. Fixed 0.8745850996959379 against the original shared schedule.

Natural row 12 paired mass 0.173771. Final fixed/reference mass ratios 0.937785 and 0.937787, about 0.948 points above the linear product prediction. Both failed the 5% mass criterion. Both Pascal errors improved by 0.171 points. At restored row 12 mass 2.597009 the ratios were 1.035514 and 1.035516. All five restored endpoint comparisons passed. Strength alone could reverse the mass effect while retaining the same profile. The profiles are very similar at this weak pulse, with natural reference separation only 0.00959 points, so the separation tolerance tells little here.

Independently checked mass by signed sums, errors and separations by distribution overlap to 1e-12 across both this run and the [fresh runs](2248-pascal-director-confirms-both-fresh-endpoints.md), and verified each applied fixed multiplier. No general fixed-factor substitution established.

Next Pascal decision. Can two constants preserve both timing and product? Divide the original 19 factors into the first 9 and last 10. Repeat the geometric mean of each block within that block, preserving its product. Compare the same endpoints on the known 1/64, 0.5, 0.75, 1 cases before fresh tests. Keep the 19-factor reference and one-factor failures.
