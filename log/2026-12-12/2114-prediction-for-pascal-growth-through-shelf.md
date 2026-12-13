## 2026-12-12 21:14 — Prediction for Pascal growth through shelf relays


Can the frozen relay carry the relative path counts of Pascal's triangle? Fixed startup replay, relay_avg_s3 at density 1, no training. Grow 16 rows from one impulse. Each child receives half from each parent (absent parent zero). Compare averaging only present parents. The latter should be flat even with nonlinear relays by symmetry. Check both with identity delays. Reference is binomial(n,k)/2**n from https://dlmf.nist.gov/26.3.

Principle: identical linear gain cancels when dividing by row mass. At first arrival subtract matched quiet, divide by signed row sum and score half L1 distance from reference. Expect <0.01 at depth 16 for +/-1/128 but >0.01 for +/-1 due to saturation. If small pulses fail too, decrease amplitude to 1/8192 to separate amplitude effects from spatially varying startup gain. Check raw mass separately. Handwritten joins supply the split. No live animal claim.
