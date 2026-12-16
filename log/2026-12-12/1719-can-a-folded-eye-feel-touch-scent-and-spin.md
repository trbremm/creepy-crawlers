## 2026-12-12 17:19 — Can a folded eye feel touch scent and spin

Base 3cd9f719. Transfer the frozen lamina to three signals without changing any pilot. Test pressure on four pillbug whiskers separately, shelter scent and BOLT delayed gyro spin. Predict sharp changes (touch and spin) transfer better than slow scent. Test a slower sampling clock on the same scent. Measure signed correlation with the clipped school target and compare a constant signal. Inspect whether a brush can be separated from an ordinary turn.

Uniform ring inputs, zero initial state and no jitter should allow summing all incoming blocks onto a single 16-point slice. Compare against the full ring to 1e-4. Cutting neighbours should change it. Break uniformity with opposite changes that cancel in the mean. This is replay on recorded simulated signals.

All three seeds transferred to spin and touch. Scent correlation at 20 ms was near zero, but at 500 ms it rose above .7. The trails mostly approach shelter. Reverse the same traces in time and check rising and falling separately at all 25 offsets. Check a complementary pair (x and 1-x, read half the difference) against single output for steady bias. Expect some weak sign scores to be an offset, and drop the pair if it hurts. Include the current gyro difference on the same brushes.

## The eye can feel a whisker

Run python -B vision/transfer.py with Node available. Nine closed-loop gap traces (widths .85, 1.05, 1.8 body diameters across the three gap fixtures), 27 BOLT approaches (three goals by three seeds, brushed left, right or clean). All tests below replay fixed traces. No creature reads the new signal.

Uniform input keeps all six columns in step at unit density, zero noise, no jitter and equal initial states. Sum source blocks into the first listener block before tanh. The 16-state version matched every column within 4.2e-7 across these inputs. Simply cutting the seams gave peak errors .109-.136. Opposite pulses in columns 0 and 3 preserved mean brightness but gave opposite signs. Keep separate states for different sensors. This experiment builds the ring first, then folds it. No speed measurement.

| Frozen seed | Whisker correlation | Gyro correlation | Scent 20 ms | 200 ms | 500 ms |
| --- | --- | --- | --- | --- | --- |
| 2 | .938 | .920 | .004 | .527 | .814 |
| 3 | .951 | .951 | .032 | .711 | .911 |
| 4 | .906 | .861 | -.020 | .356 | .711 |

Correlations use clipped fourfold input differences at each sampling rate. Across 664 substantial pressure changes with absolute target over .1, correct direction ranged from 81.6% to 97.6%. At the equivalent .8 rad/s spin-change threshold the three eyes and the existing numerical difference each caught the correct sign in the 200 ms brush window on 18/18 interventions and never crossed threshold on the 9 clean runs. Retain the existing reflex.

Scent follow-up used all 25 starting offsets at 500 ms and time reversal. These 1,765 substantial changes of each sign overlap heavily and include synthetic reversals. Correct rising/falling percentages with one eye and a complementary pair were 66.1/100 to 97.6/96.4 for seed 2, 99.4/100 to 100/100 for seed 3 and 63.7/99.8 to 79.5/88.1 for seed 4. The pair improved balance at some cost to falling detection. Next try a real trail that turns away from shelter. Ask whether diminishing scent during a roll changes the next choice of gait. Preserve the existing reflexes.
