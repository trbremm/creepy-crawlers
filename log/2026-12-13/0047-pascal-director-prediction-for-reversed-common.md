## 2026-12-13 00:47 — Pascal director prediction for reversed common offsets


Following [the centered burst](0036-pascal-director-reduces-alternating-gain-by.md), exchange each pair and negate both, keeping p-m exactly and reversing p+m. Same two delayed templates, starts 79-81, lag 384, original schedule, relay_avg_s3. For residual R = peak80/sqrt(peak79*peak81)-1 predict reversed R within 0.1 percentage point of 2 Rcenter - Roriginal, negative on both. Predict no peak timing changes or signed total flips against the original on each start. Check equal 0-256 relative, 96-256 absolute and global windows. Changed timing would indicate nonlinear peak selection.
