## 2026-12-13 08:24 — BOLT timestamp filtering and clean brake strength

Parent reproduced 40 gains and 60 losses for native-on-unknown versus available, 36 and 66 at 5 mm. Available retained 20 true returns and zero false retreats against these positive controls per loss layer. Reject blanket fallback without assuming a prevalence mix.

Challenge. Does ordering add information when the check is OR over two signed samples? Twelve new hungry starts across three seeds and two floors. The simulated local pilot still receives regular 20 ms samples. Only the validator's copy travels through the scheduled channel. At a local onset its edge and pre-peak aligned baseline are available. Each report carries its own capture heading and sequence. Align using that heading, never arrival orientation. The receiver closes after 40 ms. Timeout accepts only reports captured on the arrival tick. Unordered OR accepts any delivered at +20 or +40 ms. Buffer retains the first post-peak slot for one tick and evaluates it with the second using sequence membership. Tagged OR checks the same membership without sorting or retaining values. No condition uses a future report. A stale copy is the real first-knock rebound captured at 106 and delivered again many ticks later. This deliberately severe duplicate is not an estimated latency distribution.

Matched live action branches. Replay each schedule over fixed local sensory prefixes. Run the integrated accepted and rejected trajectories separately from identical starts. They have identical observed acceleration and heading through +40 ms. Select the corresponding trajectory only from the causal test. The first changed wheel is at +40 ms in every main case. A brake requires at least 8 mm signed prior displacement on two 100 ms rounded odometry samples delivered one tick after capture. It begins at +60 ms, lasts 100 ms and repeat steering resumes at +160 ms. Local ideal yaw, pose and velocity remain in the pilot. This is a validation-stream timing comparison, not a fully delayed controller or a 100 ms host demonstration.

Each cell is true returns / false retreats / inappropriate brakes / correct beyond 5 mm. Denominators are 24 genuine canonical and delayed repeats, 36 positive canonical, positive delayed and matching biphasic distractors, 60 total. Schedules reuse starts.

| Schedule | Strict timeout | Unordered | Buffer and tagged OR |
|---|---|---|---|
| Clean or duplicate |20/10/8/43|20/10/8/43|20/10/8/43|
| First late simultaneous either order |10/0/0/45|20/10/8/43|20/10/8/43|
| Clean plus stale rebound |20/10/8/43|20/30/24/21|20/10/8/43|
| Second arrives after deadline |10/10/8/34|10/10/8/34|10/10/8/34|
| First permanently lost |10/0/0/45|10/0/0/45|10/0/0/45|
| Both permanently lost |0/0/0/36|0/0/0/36|0/0/0/36|
| Only stale rebound arrives |0/0/0/36|20/30/24/21|0/0/0/36|

Verdict. Capture-window membership rejects stale reports. Ordering added nothing. Recovering a late first packet gained ten true returns at the cost of ten matching interference losses. Clean single, short gap 9 and expired gap 50 each retained 12/12 correct endpoints. A received positive and a missing sample are still distinct.

Clean follow-up. Thirty-six additional starts, 18 per floor and gaps 45,48,49. Compare no override, matched five-tick zero, magnitude 100 and 150 with the same timing and signed odometry. For this clean action test force the accepted branch after verifying a first-sample hit on every candidate. All nominal controls and both brakes returned 18/18 beyond 5 mm. Slick ordinary and zero each returned 6/18 beyond 5 mm. Both brake strengths returned 13/18, only 8/18 beyond 5 mm. All five remaining failures were eligible seed 3 starts, rolling forward 122-131 mm/s along the task axis at release with the stronger command. No force command sign aligned with incoming body-axis motion during either hold. Matching biphasic interference reproduced every wheel sequence exactly, reversing the desired sign. Increasing strength bought no new crossing. Next compare the seed 3 approach speed before the second pulse against the recovery time remaining. Test a weaker initial approach on measured progress only and account for single-approach losses. Avoid choosing by seed or floor.

Replay with node volumes/bolt_pascal/packet_order.cjs NEW.json and node volumes/bolt_pascal/clean_force.cjs NEW_FORCE.json. Run node volumes/bolt_pascal/check_packet_order.cjs against preserved results/packet_order.json and results/clean_force.json. No hardware commands.

File correction. I unintentionally reused the untracked filename arrival.cjs before noticing the old result existed. Exclusive output creation protected the prior result. I moved the new work to packet_order.cjs and reconstructed the old arrival.cjs generator from timing.cjs and the clock.cjs experiment. Its output exactly matched all 500932 bytes of the earlier arrival.json. The earlier untracked source text itself may differ.
