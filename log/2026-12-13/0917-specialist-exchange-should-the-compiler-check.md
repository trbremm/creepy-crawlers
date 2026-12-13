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

### Competence replay (stamp corrected: written before 09:37, before any blind live result was seen; 3 of 12 live rows of the first blind runs were printed, not read)

`python -m volumes.range_toddler` (volumes/results/range_toddler.json). Numpy runner of the exports matches the school replays to 4.4e-16 (fsum s1, relay_avg_s3, nangle_avg3x_s2). fsum_L1H3_s2 exported for this (not ready; the toddler uses it). School statistic fixed as the project adviser said: median of the *larger* of two school arrows = 0.356 (not 0.25).

RMSE of the compiled adder vs the exact sum on the toddler traffic (both laws, error back in the law's units), by input scale S:

| adder | S 0.25 | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|---|
| s1 (traffic g1) | .0132 | .0073 | .0048 | .0040 | .0036 |
| s2 (traffic g1) | .0056 | .0054 | .0054 | .0052 | .0048 |
| s3 (traffic g1) | .0158 | .0086 | .0056 | .0049 | .0045 |

Same shape on traffic g2 and g3 (within 10%). **The adders differ in kind, not degree**: s1 and s3 have an absolute error floor (error in law units ~ 1/S when cold: the domain adviser's picture), s2's error is flat in S (a relative floor: scaling cannot help or hurt it). That explains the s2+s2 "false positive": it is cold by the median rule (ratio .14 / .03) and it does not matter for that part. The median rule flags all 9 pairs at S = 0.5 (ratios .12-.16 balance, .025-.029 levelling); it cannot see this.

Per-pair predictions for the blind live runs (recovered of 192, S = 0.5 / S = 2): (1,2) ≥ 185 / ≥ 185; (3,2) ≥ 185 / ≥ 185; (2,1) 160-185 / ≥ 180; (1,3) 130-170 / ≥ 180; (2,3) 130-180 / ≥ 180. Rank at S = 0.5: the s2-adder pairs on top, s3-adder pairs at the bottom.

### 09:37 Outcome: blind live runs, evidence back to both advisers

`SUMPART=fsum_L1H3_s{a} python energy/toddler_scale.py` with gains seed g, scale S (energy/results/toddler_live_g{g}_a{a}_S{S}.json). Recovered of 192 (16 starts x g 0/.5/1 x density ½x-3x); * = blind.

| (gains, adder) | S 0.5 | S 2 | predicted at 0.5 | hit? |
|---|---|---|---|---|
| 1,1 | 168 | 187 | (known) | |
| 1,2* | 183 | 192 | ≥ 185 | ✗ by 2 |
| 1,3* | 164 | 188 | 130-170 | ✓ |
| 2,1* | 169 | 190 | 160-185 | ✓ |
| 2,2 | 191 | 191 | (known) | |
| 2,3* | 153 | 192 | 130-180 | ✓ |
| 3,1 | 129 | 188 | (known) | |
| 3,2* | 188 | 191 | ≥ 185 | ✓ |
| 3,3 | 79 | 186 | (known) | |

By adder at S 0.5: s2 562/574 (98%), s1 466/565 (82%), s3 396/566 (70%). All 9 pairs ≥ 186 at S 2 (prediction 4 holds). Prediction 3 holds: the s2-adder pairs top, s3-adder pairs bottom, in every gains seed. 4 of 5 blind pairs inside their range; (1,2) missed by 2. Scoring the two rules as selectors ("does this pair gain from a bigger scale?"): the competence call (propose for s1 and s3, not s2) is right on 8 of 9 (pair (1,2) still gained +9); the median rule flags all 9, so it is right only where flagging is right (7 of 9) and cannot separate pairs. Process slip: 3 blind rows were printed before the competence table was finished (not read; stated above).

**Domain adviser, narrowest claim.** For these three checkpoints on this robot, the *shape* of an adder's error at small inputs (an absolute floor vs flat) predicted live recovery; plain RMSE at nominal scale did not (s1 has lower RMSE than s2 at S 1 and 2, yet does worse live). One checkpoint per seed: a claim about three checkpoints, not about training seeds. Retire the median rule as a selector. Keep the ≥25% replay rule only as a *flag*, and tighten the cap: the generator blows up above k = 1 for all three adders, and recovery depends on rare large transients, so the largest input (not p95) times k must stay within 1.0x the school maximum. Applying a scale needs a blind live A/B per adder, ≥ 3 checkpoints if possible, predictions first.

**Project adviser, code-path mismatch.** The audit replays one density-1 strip export with one CloudStrip draw (rng 0) in float64; the live body calls `board.make_adders('part', m = 0.5-3)` with a fresh draw per episode in float32. On the live path (energy/results/toddler_replay_m1.json, g1, S 0.5) RMSE is s1 .0107, s2 .0102, s3 .0141, and s2's *cancel* RMSE is .0253 (audit: .0033): by RMSE on the live path s2 is not best, yet it is best live. What carries over is the curve shape (s2 flat in S, s1/s3 ~1/S). Density is a co-equal factor the audit cannot see: the S 0.5 failures sit at m ½x and 1x (g2a3: 33/48 and 25/48 there, 47 and 48 at 2x and 3x). Traffic was recorded at g = 0 with exact adders; a cold part changes its own inputs in closed loop. Narrowest claim: on this one board, the slope of error vs input scale on one density-1 draw separated the three fsum adders and agreed with the blind live ranking.

**What I keep.** `volumes/ranges.py` stays a warning: the median ratio labels cold/hot, the competence sweep decides whether a *proposal* appears, and the cap is now the domain adviser's (largest recorded input x k ≤ school max). On the cold toddler variant this turns the proposal into x2 on balance and x4 on levelling for s1/s3, none for s2 (test_ranges, 5/5). The live x4 (S 0.5 → 2) results above are the only live scale evidence; the capped x2 has not been run live. Lead submitted to the verification pool with the project adviser's rerun criteria; it makes no part ready (fsum s2 is not ready).

Next: run the audit on the live code path (m 0.5-3, ≥ 8 draws, float32) so the sweep sees density; then a blind live A/B of the capped proposal.
