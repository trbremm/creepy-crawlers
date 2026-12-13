## 2026-12-13 08:53 — BOLT shell exchange and issued command forecasts

Parent reproduced slick 8/10/12 strict and 5/10/12 beyond 5 mm. Cap kept 12/12 slick t50, changed five nominal. Uniform missed four slick. Stronger slick brake mean release was 118.37 to 116.76 mm/s. World 454920 used -100 from tick 153 in both cases with entry 147.42/146.58 and release 131.93/118.39. Those different states left the cause uncertain.

Reciprocal diagnosis. Recreated all 48 original base and cap endpoints exactly using the existing approach_cap runner. Fifteen pairs entered with matching command and clock. At entry, change motors, shell rim (world-plane surface velocity encoding angular speed), position plus velocity, or heading plus yaw rate. Hold the same five pairs through release. Sham and all dynamic fields exchanged reproduce each original release exactly. Recompute motor load from normalized commands. All runs have finite nonnegative kinetic energy, bounded motors, finite slip and no wall. Partial swaps change momentum, slip and energy by construction, representing a diagnostic initial condition rather than a feasible free transition. No hidden state enters a control decision.

World 454920. Endpoint in mm replaying the receiver's original subsequent steering and then the donor's original steering from the same release. The intervened body cannot feed back into those sequences.

| Base receives cap fields | Release mm/s | Receiver endpoint | Donor endpoint |
|---|---:|---:|---:|
| Sham |131.934|8.276|8.294|
| Motors |129.746|5.770|5.789|
| Shell |120.195|-5.186|-5.132|
| Translation |131.412|7.618|7.636|
| Yaw |131.934|8.276|8.294|
| All |118.389|-7.318|-7.257|

Reciprocal shell-only replacement in the cap body raised release from 118.389 to 129.224 and flipped -7.257 to +5.132 mm or +5.113 with donor steering. Neither motor lag nor translation alone flipped either direction. Base slip fell from 56.425 to 7.526 mm/s and kinetic energy from 4.186 to 3.322 mJ after shell replacement. This explains a crossing on this start. Across seven slick pairs, average forward shell and translation effects were -5.562 and -5.008 mm/s, reverse +6.391 and +6.473. Motors alone averaged -0.910 and +0.809. In eight nominal pairs translation dominated at -8.974 vs -4.463 for shell. These nonlinear interventions need not add.

Observed prediction. Fit linear ridge with penalty .01 excluding intercept to 31 eligible runs of the prior suite only. Forecast signed velocity at the end of the brake along the last received rounded heading, oriented opposite the issued command. Inputs are rounded positions 100 ms apart with 20 ms delivery, sample age, and common drive from the ten preceding issued pairs. Positions supplied by the actual simulation are used only after rounding. Response labels use actual velocity for evaluation and fitting, never as an input. Every last issued pair before braking had zero common drive, so that control equals a constant mean. The observed history uses a ten-tick average, not a simulator state estimator.

Fresh 36 starts. Both baseline and cap ran with native signed validation and unchanged steering locks. 47 eligible trajectories on 24 starts with 23 matched pairs. The loss condition replaces all five held commands by zero in a diagnostic rollout from the same state. At issue time this changes no input. Additional phases resample only the predictor's observation clock, holding the underlying pilot run fixed.

| Mean absolute error mm/s | Constant or last | Motion and age | Motion, age and history |
|---|---:|---:|---:|
| Delivered, assigned phase |25.01|26.15|15.55|
| Delivered, five phases |25.22|26.35|15.92|
| Brake lost, assigned phase |28.28|34.42|31.54|
| Brake lost, five phases |27.84|35.08|30.96|
| Delivered cap minus base change, assigned phase |14.05|9.16|15.40|
| Delivered cap minus base change, five phases |14.04|10.00|15.15|

History improves absolute forecasts with delivery but worsens prediction of how much the cap changes the outcome. It cannot certify delivery or prove that observed slowing came from a command. This is a fixed observer on simulated runs. Native steering still uses ideal 20 ms pose and heading. No hardware evidence.

On these fresh starts cap gave 36/36 true returns vs 29/36, 33 vs 28 beyond 5 mm. Matching biphasic interference reproduced every wheel sequence, so the seven new crossings also give seven false retreats. Singles approached in all cases and 30/36 reached 50 mm in either arm. Mean 1.6 s distance fell from 101.49 to 96.00 mm. No selection by floor or seed.

Verdict. Shell motion is decisive in the motivating example. Before using a forecast for action, test whether recent change in common drive or drive relative to measured progress predicts paired differences beyond progress alone. Use fixed command budget and a fresh matched intervention. Keep release predictions separate from any receipt diagnostic.

Replay node volumes/bolt_pascal/shell_exchange.cjs NEW.json and node volumes/bolt_pascal/check_shell_exchange.cjs. The generator loads the unchanged prior runner before its dataset loop. Checker reads preserved results/shell_exchange.json. Exclusive new paths used for both scripts and result.
