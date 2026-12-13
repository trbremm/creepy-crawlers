## 2026-12-13 16:21 — Listening for a weak knock

#55 follows #53. Manager coordinating. Blind reader predicts recovery but warns of ringing. Project reader warns of searching many alignments. Treasurer recommends three paired batches, equal false alarm comparisons, one diagnostic and no retraining.

Prediction before testing. With three hard onsets, some normally missed fourth knocks still leave peaks above .20 and below or equal to .50. Search local peaks separated at least 120 ms from hard onsets. Use only locations compatible with four contacts on a grown branch. Reject ambiguous reads. Compare the strongest peak anywhere followed by the same decoder, a global .20 onset gate, shifted peak times and no rescue. Look for more correct words without more wrong ones or more commands on three-impact blanks. Also compare at matched blank counts. Count all errors even when the baseline already fires. A correct label can still be guessing.

Three fresh seeds 13217, 14629, 15803. For each sensor difficulty .25 and 1, each label, each omitted site, each remaining target, twice per batch. 50 ms gap SD as before. Pair four physical knocks with exactly the same world silencing the target too. Preserve noise and sampling. For the diagnostic require the same three hard detections in both, one per remaining cue, and inspect where the selected peak fell against the hidden target (0 to 180 ms host lag, nearest preceding impact). Test by batch. No word, timing origin or omission supplied to the reader. Grow from four exact partial lessons per name before evaluation.


## 16:26 — Keep the evidence, withhold motor authority

The frozen stationary BOLT ear provides a score at each sensor sample. The four learned rows came from #53's incomplete lessons. With exactly three ordinary onsets, probe the delay line at each possible fourth arrival before consulting its score. Mark times yielding one unique name. Pick the strongest eligible local peak over .20 up to .50. This hand-built readout can choose between competing names by peak strength. It uses the whole recording, including later cues. No change to sensory weights or real-time sensing. Global peak uses the same spacing and then asks the line once. Shift rotates the compatibility mask by half the sample count relative to the scores.

Three batches × 160 paired worlds × two sensor levels. Within each pair, set one gain to zero after preserving the random draws. Verified identical sample timestamps and scores before the target, plus unit-gain equivalence. The two levels share rhythms. Counts below are correct / wrong / withheld among 480 four-impact trials, then any command among their 480 three-impact twins. The three-impact twins are invalid inputs under the one-loss contract, even if the remaining rhythm suggests a word.

| Reader | Intermediate | Hard |
| --- | --- | --- |
| Frozen .50 gate | 122 / 2 / 356 · 5 | 36 / 2 / 442 · 8 |
| Lower all gates to .20 | 150 / 11 / 319 · 31 | 45 / 6 / 429 · 29 |
| Strongest weak peak then decode | 184 / 14 / 282 · 27 | 77 / 4 / 399 · 40 |
| Learned contact windows | 190 / 15 / 275 · 30 | 80 / 4 / 396 · 44 |
| Shift windows | 142 / 12 / 326 · 24 | 38 / 6 / 436 · 14 |

Match the global peak's false commands retrospectively using the same blanks. Guided got 186 vs 184 at 27 false commands and 76 vs 77 at 40. Descriptive only. At the original .20 cutoff the guided reader added 26/17/25 correct by batch and 5/8/12 extra blank commands at intermediate, 13/20/11 and 9/10/17 at hard.

Only 36 and 23 pairs had the exact same three hard detections correctly timed to the three cues. In these, 13 and 8 guided reads got both the target time and label right. In 12 and 7 respectively, silencing the impact also lowered that very sample to .20 or less and silenced the reader. These strict recoveries split 4/4/4 and 3/4/0. Any command on the paired three-knock inputs occurred 6 and 6 times. Strongest-anywhere gave 11 and 7 strict recoveries. Both advisers agree some evidence survives and there is no consistent advantage to letting the geometry choose first. The hard result varies sharply across batches.

Replay docs/frankenbolt/ear.html, section 03. Again seed 14629107. At 1512 ms the second tap has score .362, falling to .009 when muted. A bigger peak .403 at 2845 ms cannot complete the word. Here seed 13217007. Even with the fifth knock muted a .347 peak at 3344 ms completes stop. The last real impact was at 2056 ms. These are selected demonstrations. Chrome verified both at 390 and 1280 px, including that stop here cannot touch the simulated motor.

Run node sphero/check_weak.cjs against sphero/results/weak_frames.json.gz. Saved report sphero/results/weak.json. Regenerate traces with node sphero/weak_frames.cjs and a fresh output filename. The prior geometry regression passed. The older check-tapear.cjs named by a source comment was absent. Used unit-gain controls and the paired checks here.

Decision after about five minutes, two advisers, Treasurer, 1,920 stationary recordings and one localization diagnostic. Stop before retraining per allocation. Prior treasury outstanding 2,614,784 cached, 38,057 uncached, 12,612 output tokens, none cleared. No evidence-batch credit, aggregate turn tokens unavailable. We expected timings to improve selectivity. Most gains survived removing that selection. Next test whether the ear can learn the normal background peak distribution conditional on its own recent knocks, then ask for evidence above that expectation.
