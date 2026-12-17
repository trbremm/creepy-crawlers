# When can cell 6 respond again?

Starting at 5c79941b. Lookup on kraken recovery pulse gave L231. Reuse cell-trace's fixed senses, two tip signals and matched .4 probe. Prediction before measuring. I expect compression to ease within three ticks (60 ms) because the path is short. If the pulse gates recovery, at least one phase quarter should need an extra tick consistently across six beats. Otherwise look for a short local effect instead.

Anchor the second touch at each original start. Compare its incremental response after the first with the same second touch alone. Require the difference between these ten-update cell 6 waveforms to have norm at most 10% of the solo response norm, at this and every longer tested gap through 540 ms. Count overshoot as incomplete recovery. Also inspect signed update 4, motor commands and stricter or looser thresholds.


Before running, the time-axis question changed the control. Lookup on hypervolume time axis found [time gluing](../2026-12-13/1222-walking-around-the-time-face-of-a-hypervolume.md), where one detector could miss changed paths. Compare more than a single tick. [Chorus](https://github.com/trbremm/creepy-crawlers/commit/86a9db13) separated arrival gradient from one-way wiring. [Pulse recall](https://github.com/trbremm/creepy-crawlers/commit/0cdb233a) showed a strength confound. Use existing paths in Cortex, without installing Chorus. Inject a small pulse in neighbour channel 7 or one stage later in 5. Match isolated cell 6 arrival amplitude for each route. Predict maximum interaction when arrivals coincide, shifting by one tick in opposite directions when swapping routes. A peak that stays at simultaneous injection would reject this. This compares different paths, not a pure delay intervention.

Follow-up after seeing the delays. All 16 long cases were arm 7 then 5, at offsets 9 to 16 of beats 1 and 3. Borrow the history separation from Frankenbolt cloud and the hypervolume shelf. The adapting touch receptor retains .975 of its expectation per tick. Predict resetting just the first tip expectation after the first tap removes the long cases. Carry only that expectation in a second control. Do not equate this software history with plastic material.


Second follow-up. The only other adjacent tip contacts are arm 4 at 426 to 433 and 480 to 487. A one-step lateral path to arm 5 predicts the exact long windows. Inspired by the spacing change in [Chorus seam rhythm](https://github.com/trbremm/creepy-crawlers/commit/83267501), move only that bit by seven ticks. At a fixed ten-tick gap expect the 16 cases above 10% error to follow exactly, and disappear when erased. Leave original jet phase labels and every other recorded sense fixed.


The ten-tick pattern shifted exactly as predicted. At original high times the absolute mismatch was slightly smaller with the third touch present. Check all nonzero gaps for the same relocation, and use an absolute tolerance equal to 10% of the mean solo norm across original starts.

## Reproduce

From the root with Node 22 run `node kraken/recovery.mjs`, `node kraken/arrival.mjs`, `node kraken/third-tip.mjs`, then `node kraken/recovery-summary.mjs`. Serve docs over HTTP and open kraken/phase.html#recovery. [Chart](../../kraken/results/recovery.png). One seed 11 swimmer, original layout, replay of the senses from the moving body. The animal never receives the analysis clock. No genome or wiring changes. These are overlapping starts, not independent animals.

## Two timescales

[Recovery](../../kraken/results/recovery.json) anchors the second tap at ticks 418 through 577. Beat boundaries come from relative-phase.json. Inject a single tip bit in each sender. Within each gap row the four entries are relative waveform error, signed sample ratio at the usual arrival, relative eight-command waveform error and response norm ratio. The error is the Euclidean norm of (both minus first) minus (second minus neither), divided by the norm of (second minus neither). Gaps start at zero. Zero gap motor norms reproduce tip-pairing. A missing gap in the history controls means no intervention was possible before simultaneous taps.

| First then second | 40 ms | 60 ms | 220 to 300 ms |
|---|---:|---:|---:|
| Arm 5 then 7 | 28 | 132 | 0 |
| Arm 7 then 5 | 1 | 143 | 16 |

The median is 60 ms. At 60 ms itself 317 of 320 passed, but 13 failed again at longer gaps. The stricter sustained rule matters. At 15% tolerance every case recovers at 40 ms. At 5%, 26 of the reverse cases still fail at 540 ms. A single arrival sample gives long cases up to 340 ms at 10%, while commands take up to 160 ms. There is no unique refractory duration.

With recorded sender streams and one negative channel 7 increment per sender (.2 or .4), cell 6 recovers by the first nonzero gap of 20 ms at both strengths in all starts. This changes drive and feedback together. Reset only the first arm 7 tip receptor expectation to its untouched value immediately after its tap and all 160 recover at 60 ms. Keep only that expectation change in an otherwise untouched state and the same 16 long cases recur. This is a supplied adaptation rule. The slow tail does not require the receiving cell to stay saturated.

## Does it follow phase?

No phase quarter consistently required an extra tick across all six cycles. All 16 long cases lie 9 to 16 ticks into beats 1 and 3. [Third tip](../../kraken/results/third-tip.json) replays from tick 390, reproducing the original relative errors within 1e-7 across every nonzero gap. Move only arm 4's recorded tip bit seven ticks later. All 16 long cases move seven ticks later, with slightly different recovery durations. Erase that bit and all recover at 60 ms. The shift is relative to the original jet phase, without forcing a new jet trajectory.

At the original 16 starts and 200 ms gap, with versus without arm 4 contact, mean solo norm is .642 vs 1.063 and mean absolute mismatch .0698 vs .0782. Relative error rises from 7.36% to 10.89% because the solo signal shrinks. Use a fixed tolerance of .10465 (10% of the original mean solo norm) and all 160 arm 7 then 5 cases recover by 60 ms in each of the three replays. The long relative times tell us about sensitivity to concurrent touch. They do not establish a periodic gate.

## Arrival as a coordinate

[Matched routes](../../kraken/results/arrival.json) clamp sender recordings and inject one algebraic increment per side. Invert the unchanged tanh path at the baseline to match the first isolated cell 6 change to .22 or .11 within 1e-10. Channel 7 travels through 5, while channel 5 skips one update. Slide the second launch from -40 to +40 ms. Measure the norm of the departure from addition over nine updates beginning two ticks before the first launch, divided by target amplitude.

At .22 the largest interaction coincides with matched arrival in all 160 starts for each route. Equal routes peak at zero offset, 7 then 5 at +20 ms, 5 then 7 at -20 ms. At .11 agreement drops to 151, 138, 136 and 136 of 160 for routes 77, 75, 57 and 55. This is a controlled comparison of arrival and strength, not a demonstration of intentional scheduling. Next test whether unexpected physical contact predicts these windows with body feedback restored.
