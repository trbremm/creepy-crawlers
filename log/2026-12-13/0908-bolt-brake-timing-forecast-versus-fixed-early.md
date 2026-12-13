## 2026-12-13 09:08 — BOLT brake timing forecast versus fixed early command

Parent reproduced reciprocal shell-only endpoint flips +8.28 to -5.19 and -7.26 to +5.13 under receiver steering and the same signs under donor. Delivered MAE motion to history 26.15 to 15.55, paired error 9.16 to 15.40, missing delivery history 31.54 vs mean 28.28 mm/s. 29 to 36 true crossings offset by interference. One diagnostic causal effect, no useful selector yet.

Challenge. Is the history model mostly identifying different kinds of starts? In the integrated rolling simulation compare five ticks of braking then five ticks of zero with the reverse. Command magnitude 100. Both schedules issue the same total commands and sum of squared commands 100000 across two wheels, without claiming equal physical work. Every path locks the initial steering pair for 100 ms. At approved repeat +40 ms, decide the two-slot order. At +60 ms begin the first 100 ms slot. Resume steering at +260 ms, exactly the same for both orders. Matching prefixes asserted through dispatch. Native pilot retains ideal pose and local 20 ms sensing. Synthetic 100 ms position and heading reports arrive one tick after capture.

Predictions. Fit separate early and late release-speed and endpoint models on 31 earlier eligible paths from approach_cap, ridge .01 except intercept. Freeze before exam. At the approval tick use only the last two arrived positions rounded to mm, heading rounded to degrees, packet age, issued brake direction and ten common commands through the tick before approval. Last means last nonzero common command in that history. Change is the recent five average minus the previous five average. Motion includes age. No seed, floor, future reading or delivered status enters the fit or selection. At evaluation choose the lower predicted projection for a genuine repeat. Regret is the resulting projection minus the smaller actually achieved projection in mm. Outcome speed projects release velocity onto the reported heading, positive in the direction opposite the issued brake. No action selection uses the later speed packet.

Exam. 36 fresh starts crossed with base and capped approach. 46 eligible paths from 23 starts, each in both policies. Eleven starts seed 1 and twelve seed 3. Seed 2 never met the motion gate. Ineligible paths leave ordinary steering intact. Within each start the first three errors below are mean absolute errors of release speed, of late minus early speed and of late minus early endpoint. The first is absolute across both arms, the latter two paired. Ranks and regret score the endpoint. Fixed choices require no forecasts.

| Rule | Speed mm/s | Speed difference mm/s | Endpoint difference mm | Better endpoint chosen /46 | Regret mm |
|---|---:|---:|---:|---:|---:|
| Fixed early | | | |39|0.034|
| Fixed late | | | |7|7.296|
| Constant |30.69|2.20|7.34|39|0.034|
| Motion |31.05|2.23|7.37|39|0.034|
| Last |24.86|2.20|5.65|39|0.034|
| Average |18.68|2.13|4.28|39|0.034|
| Motion and last |20.63|2.34|4.87|42|0.012|
| Motion and average |16.40|2.33|3.91|43|0.009|
| Motion and change |16.20|2.02|4.42|39|0.034|
| Motion, average and change |13.09|2.03|3.38|42|0.015|

Every fitted rule and fixed early scored 38/46 returns and 35 beyond 5 mm. Fixed late scored 28 and 27. Slick favored early in all 22 paths, costing 14.93 mm on average if late. The only improvements over early were nominal, where all paths already returned beyond 5 mm. On nominal the combined model improved absolute speed error 27.67 to 11.64, on slick 34.73 to 14.67. Mean alone was slightly better on slick at 14.37.

Cross-check within the same physical start. Predict cap minus base release speed under each order, averaging the two absolute errors. In nominal seed 1, nominal 3, slick 1, slick 3 the motion model gave 6.04, 4.40, 12.48, 15.58 mm/s. Adding both history features worsened each to 10.29, 13.50, 21.35, 25.48. Average alone gave 5.20, 8.66, 8.01, 12.57. The combined improvement on absolute levels cannot establish accurate responses to a changed approach. The strata do not prove a specific hidden proxy.

Old skills. Singles and positive distractors retained all 36 signs in each approach. 30 singles in each reached 50 mm. Across all starts fixed early returned 28 base and 35 capped, with no paired sign changes from the previous single 100 ms brake then steering. Matching biphasic interference reproduced all true wheels under each schedule, so every true return corresponds to a false retreat on that label. No strict benefit from an extra hold.

Post-command evidence only. Compare the latest available velocity estimate at release with the earlier measured progress. Actual projected speed at release was lower than the earlier estimate in 46 early and 41 late paths. The two-position observer reported lower in 36 and 25 and got the comparison right in 36 and 30. Its absolute release-speed error was 35.24 and 39.76 mm/s. This only tests a decrease, not arrival of a command or a threshold sufficient to finish a return.

Verdict. Keep one early hold as comparison. Parent review checked whether better timing rankings changed actual returns. The saved trajectories show 43/46 better endpoint choices with motion and average history versus 39/46 with fixed early timing. Both returned on the same 38 paths. Matching interference remains a limit on recognition.

Stopped after this batch at the owner's request. The remaining failed capped start is an open question. No follow-up is scheduled.

Run node volumes/bolt_pascal/slot_rank.cjs NEW.json followed by node volumes/bolt_pascal/check_slot_rank.cjs and node volumes/bolt_pascal/slot_prior.cjs NEW_PRIOR.json against preserved results/slot_rank.json. The latter replays the prior single hold and verifies eligibility. Only exclusive new paths created. Local simulation only.
