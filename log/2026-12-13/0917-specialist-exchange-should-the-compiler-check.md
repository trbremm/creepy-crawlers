## 2026-12-13 09:17 — Specialist exchange: should the compiler check input range by traffic median or by part competence

Role: SPECIALIST COORDINATOR for the compiler (owner 2026-12-13 09:11, "another serious push on the compiler"). Question: what should the volume compiler check, and do on its own, so every frozen part on a board is fed inside the range it was schooled on? Trigger: the toddler support adders run cold (PR 243, LOG 2026-12-13 02:30) and nothing in a board's types catches it. Stop at a shipped check whose flags have been tested blind against live outcomes; the owner keeps any CI gate.

**Advisers** (both started fresh, 09:20; replies saved in this entry):
- *Domain* (compilers / quantization calibration; brief only, no repo): a frozen adder has a roughly **absolute** error floor, so relative error blows up on cancelling ticks and when fed small; scaling up helps until tanh saturates. Record a **competence envelope** (absolute error vs input scale, separately on near-cancelling pairs) measured by running the frozen part; allow rescaling only for parts measured **homogeneous**. Favourite: profile on recorded traffic (like post-training quantization) with interval bounds as a hard guard. Would abandon it if the envelope shows a relative floor (then scale is not the cause; cancellation is, and only a retrained part fixes it).
- *Project* (repo, read-only): warn, never gate, never auto-insert; per-part school range from metadata (like the density block); audit on traffic recorded through the exact reference (scaffold-as-reference), not through the cold part. Pointed out two defects in my draft `volumes/ranges.py`: (1) audit compares the *larger* input per tick with the school median of *one* input (~0.35 vs 0.25 for two uniform arrows); (2) the family key misses field_school's oppose arm (b = -a + small), which schools fsum on cancelling pairs. Strongest objection: **toddler gains s2 + adder s2 at scale 0.5 is 5x-25x "cold" by the median rule yet recovers 191/192**, so a median-ratio flag already has a false positive.

**First disagreement.** Is the median ratio (traffic vs school) the right statistic, or must the check use the part's own measured competence (error vs scale, on cancelling ticks)? The project adviser's s2 case separates them.

**Design of the test.** Frozen: shelf adders fsum_L1H3_s1/s2/s3, density-1 strip exports (volumes/boards/strip/), float64 numpy runner of the exported weights (checked against the school replay). Traffic: `JOB=record python energy/toddler_scale.py` (gains s1-s3, starts 900000-900003, exact adders, 18-19k ticks each). Two predictors per (gains k, adder j, scale S):
- *median rule*: cold if median(larger input length) x S < school median(larger input)/3 (school statistic sampled from the generator).
- *competence*: replay the compiled adder on the traffic x S, error vs the exact sum one tick late (/S), RMSE on all ticks and on cancelling ticks.
Outcome: recovered of 192 live starts (16 starts x g 0/.5/1 x ½x-3x). Known (used to frame the question, not blind): (1,1) 168/187, (2,2) 191/191, (3,1) 129/188, (3,3) 79/186 at S = 0.5/2. **Blind set**: the five pairs never run, (1,2), (1,3), (2,1), (2,3), (3,2), at S = 0.5 and 2, run after the predictions below.

**Predictions** (written before the blind runs):
1. Competence: absolute error roughly flat in S at small S (domain), so error/S falls as S grows up to ~2-4 (toddler replay found monotone to 4).
2. Every S = 0.5 case is "cold" by the median rule (traffic is 5x-25x below), so the median rule cannot tell s2+s2 from s3+s3: it flags all 9 pairs.
3. The competence replay ranks the pairs: the adder seed decides more than the gains (s2 adder best). Predicted live order at S = 0.5: adder s2 pairs ≥ 185/192, adder s3 pairs worst (< 130), adder s1 between.
4. At S = 2 all nine ≥ 180/192.
Would change my mind: a blind pair whose live result contradicts its competence rank by more than one place, or an S = 2 pair below 170.

### 09:50 Competence replay (before any blind live result was seen; 3 of 12 live rows of the first blind runs were printed, not read)

`python -m volumes.range_toddler` (volumes/results/range_toddler.json). Numpy runner of the exports matches the school replays to 4.4e-16 (fsum s1, relay_avg_s3, nangle_avg3x_s2). fsum_L1H3_s2 exported for this (not ready; the toddler uses it). School statistic fixed as the project adviser said: median of the *larger* of two school arrows = 0.356 (not 0.25).

RMSE of the compiled adder vs the exact sum on the toddler traffic (both laws, error back in the law's units), by input scale S:

| adder | S 0.25 | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|---|
| s1 (traffic g1) | .0132 | .0073 | .0048 | .0040 | .0036 |
| s2 (traffic g1) | .0056 | .0054 | .0054 | .0052 | .0048 |
| s3 (traffic g1) | .0158 | .0086 | .0056 | .0049 | .0045 |

Same shape on traffic g2 and g3 (within 10%). **The adders differ in kind, not degree**: s1 and s3 have an absolute error floor (error in law units ~ 1/S when cold: the domain adviser's picture), s2's error is flat in S (a relative floor: scaling cannot help or hurt it). That explains the s2+s2 "false positive": it is cold by the median rule (ratio .14 / .03) and it does not matter for that part. The median rule flags all 9 pairs at S = 0.5 (ratios .12-.16 balance, .025-.029 levelling); it cannot see this.

Per-pair predictions for the blind live runs (recovered of 192, S = 0.5 / S = 2): (1,2) ≥ 185 / ≥ 185; (3,2) ≥ 185 / ≥ 185; (2,1) 160-185 / ≥ 180; (1,3) 130-170 / ≥ 180; (2,3) 130-180 / ≥ 180. Rank at S = 0.5: the s2-adder pairs on top, s3-adder pairs at the bottom.
