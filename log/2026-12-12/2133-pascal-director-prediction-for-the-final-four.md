## 2026-12-12 21:33 — Pascal director prediction for the final four rows


Test the [previous decision](2127-pascal-director-selects-the-late-relay-block.md) with one frozen relay_avg_s3 at startup, quiet boundaries, equal splits, +/-1. Apply the same factor 128 excursion rescaling to rows 9-12 only or 13-16 only. Replay none and both as controls. Check the paired sum gain before each block and half L1 shape error at rows 12 and 16. Expect relief at 9-12 to improve row 12 but drive later compression through increased gain. Predict 13-16 alone beats 9-12 alone by over 0.01 at 16 and improves on baseline. Reverse the choice if 9-12 wins by that margin and improves on baseline. Otherwise leave localization open. No intrinsic row claim without matching inputs.
