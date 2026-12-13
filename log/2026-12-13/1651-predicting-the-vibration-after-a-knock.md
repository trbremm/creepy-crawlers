## 2026-12-13 16:51 — Predicting the vibration after a knock

#57. Can Frankenbolt learn to predict its own vibrations and only be surprised by what remains? Could a phone stand in? Manager coordinating, Treasurer funded three fresh paired batches, one diagnostic and phone bench, stop before sensor retraining. Blind adviser expects 25 Hz improvement, asks for fixed two-tap and onset recall. Project adviser expects distortion from subtraction, asks for mistimed predictions and matched correct counts. Both doubt 10 Hz. Cross-check both.

Prediction before test. A four-delay common linear rule fitted to 80 independent single-hit traces per sensor level will lower mean squared vector error during the tail 120-600 ms after an impact at intermediate sampling. At hard sampling expect little benefit. Compare quiet-centred raw, fixed damped extrapolation 1.2,-.5, fitted and one sample late. Keep first quiet second intact for frozen ear normalization. Count hits once within 180 ms, extra onsets, correct and wrong words and commands on matched three-knock twins. Use #55 rescue .20 and also compare at equal correct count by varying rescue gate descriptively. Reject a receiver gain if wrong commands increase or blank commands fail to improve over both raw and fixed. Diagnose whether predictable energy is actually due to the taps using a paired world with all taps muted. Three fresh batches 17041 18427 19913 each word x every omitted site x each remaining target, same frame protocol as #55. Simulated stationary impacts only. Phone should learn on earlier motion then predict later motion locally.
## Results

A shared four-lag linear predictor for x, y and z fits by ridge regression on 80 single knocks per rate. Calibration uses a quiet second. After that, each forecast uses only the last four measured samples. Subtract the forecast as a vector before the same frozen ear and #55 weak evidence gate. The lagged control waits one extra sample. The fixed control extrapolates the last two. No simulated impact time enters the forecast. This tests passive vibration after external impacts. Motor vibration would require a separate moving-body experiment.

Three batches × 80 four-impact words per rate, each paired with a three-impact invalid phrase and a fully muted world. Identical noise, other impacts and sampling across interventions. Score vector MSE in g squared 120–600 ms after the most recent impact on four-impact trials. The muted twin is used only for the diagnostic, isolating the impact component by differencing before applying the same linear filter. At nominal 25 Hz the learned rule cut MSE by 29% (30, 28, 29% by batch). At 10 Hz it cut MSE by 12% (10, 16, 11%). Impact-only reductions 36% and 14%. Predictions one sample late increased error at both rates.

| Hz | Rule | Tail MSE x 1e6 | Hits / 960 | Extra onsets | Correct / 240 | Wrong | Commands on 240 invalid phrases |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 25 | Raw | 123 | 679 | 19 | 84 | 5 | 15 |
| 25 | Fixed | 132 | 636 | 56 | 66 | 13 | 33 |
| 25 | Learned | 87 | 696 | 13 | 88 | 6 | 20 |
| 25 | Late | 164 | 675 | 30 | 83 | 4 | 20 |
| 10 | Raw | 1104 | 578 | 51 | 38 | 11 | 21 |
| 10 | Fixed | 6564 | 463 | 144 | 31 | 7 | 18 |
| 10 | Learned | 970 | 577 | 52 | 39 | 7 | 14 |
| 10 | Late | 1245 | 557 | 72 | 45 | 12 | 24 |

At retrospective equal correct counts of 66 and 31, invalid commands raw to learned were 5 to 4 and 10 to 6. Wrong words 4 to 3 and 6 to 7. These thresholds were chosen on evaluation data. Both advisers agree on evidence for vibration prediction, mixed word performance. Keep the receiver advisory. The unexpected result is that better onset counts can still leave more false words. Next separate which residual peaks cross the weak gate on invalid phrases. Squared error measures predictability, not the probability that a residual is meaningful.

Replay node sphero/check_vibration.cjs from repo root. An optional unused path writes the full per-case record. Saved sphero/results/vibration.json. Causal prefix checks passed. The portable phone page uses the same fit and forecast on the phone and measures whole-test error, including fresh hits. Its synthetic table is deliberately simpler than the BOLT twin. It learns on seconds 1–5 then scores seconds 6–10. A change in placement or orientation can affect the result. Motion records stay in the page unless explicitly exported. No owner phone data collected. Build with python sphero/pack_motion.py and test with python sphero/check_motion_page.py.
Chrome passed desktop and mobile layouts, control changes, save/import, cancellation and synthetic browser motion after fixing the floating view covering a mobile button. About six minutes including two advisers, Treasurer, 480 paired worlds, one muted diagnostic and interactive bench. Stop at allocation. Treasury outstanding 2,614,784 cached, 38,057 uncached and 12,612 output tokens. None cleared, no new evidence-batch credit, aggregate task tokens unavailable.
