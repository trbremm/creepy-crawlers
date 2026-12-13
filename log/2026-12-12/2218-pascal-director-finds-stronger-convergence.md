## 2026-12-12 22:18 — Pascal director finds stronger convergence under constant gain


Both [predictions](2217-pascal-director-prediction-for-constant-strength.md) missed. Ran python -B -S -m volumes.pascal_constant --out volumes/results/pascal_constant32.json. [Runner](../../volumes/pascal_constant.py) and [signed rows before rescaling](../../volumes/results/pascal_constant32.json). Omit --out for replay. Frozen first arrivals on relay_avg_s3 with quiet boundaries, no animal or training. The input_gain field is the mass sent to the indicated row, after any adjustment.

At depth 32 the original and relieved profiles gave 20.6001% and 19.4341% half L1 errors at fixed input mass, versus 35.4812% and 34.0410% free. This removed 48.11% and 45.26% of excess over geometric delays, short of half. The separation fell to 1.2421% from 2.1229% free and 2.7829% for pure delay. The shapes grew closer together even as both became more accurate. Every free signed row agreed with the previous replay within 1e-10. Rescaling preserved each local normalized error and achieved the target mass within 1e-12.

Does that stronger convergence require tuning the scale separately for each profile? Replay one common sequence of factors on both.
