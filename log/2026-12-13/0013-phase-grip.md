## 2026-12-13 00:13 — Two kinds of grip signal on one field

[Prediction](0009-phase-grip-prediction.md) · [Field](../../docs/tentacle/grip-wave.mjs) · [Arm](../../docs/tentacle/moving-grip.mjs) · [Isolated results](../../walk/results/tentacle_grip_wave.json)

In Long reach, at ticks 2–4 the first neighbour asks, receives the grip on a repeat and still bears pressure after its neighbour's sucker switches off. Each tick spans 20 ms. The earlier receiver comparison, overlap counter and stored shared-load flag have been removed. Receiver selection (including the 20% tip preference), active cup, suction scaling, gap handling and after-the-fact confirmation remain explicit. There is no new trained checkpoint.

Each arm has one real 16-point array. Outer cup k from 0 to 7 writes a cosine with k + 1/2 turns around the sampling ring. Each powered contact writes the corresponding sine. Products of the modes contain integer harmonics, giving separate projections on these evenly spaced sites. All signals add into the same field. Project the previous request onto the current candidate axis after one tick. Squared amplitude of current plus delayed, divided by four, is 1 for a repeat and 1/4 for a different or absent predecessor. Threshold .5 follows the earlier listening tree. Two support projections summing above 1.5 show that both cups were powered under pressure. This is explicit geometry on a simulated field with a fixed basis. It uses 16 real coordinates for 16 modes and makes no capacity or efficiency claim.

### What actually mattered

All 9 × 9 successive request combinations including silence, crossed with all 256 masks of powered contact, gave 20,736 correct timing and support decisions. 8,192 continuous samples also passed. Mirroring the spatial assignment or reversing both signs preserved the result. Reversing just the delayed request lost 2,048/2,048 repeats. Putting every cup on one mode caused 14,336 false triggers. Collapsing support onto request caused 8,192. Shifting only support toward request by 15° produced zero errors, 25° gave 8,192 false triggers. Even a single loaded candidate with no preceding request crosses the threshold when (1 + sin(error))² / 4 exceeds .5, about 24.47° in this direction. No general noise margin follows.

The predicted alternating polarity worked, but a stationary carrier and matched reader worked equally well. The live version drops the extra clock. The one-tick delay and quarter-turn phase offset remain. No Pascal transport or delayed resonance is assumed.

### Regression and next port

Both clocked and stationary versions reran all 48 previous closed-loop MuJoCo fixtures. The stored histories for 62 + 66 near and 823 + 831 far ticks matched exactly, including relief, strain sum, contact, site, pending cup and transfer count. End tick, deliveries and slips matched too. These are previously examined cases. Chrome reproduced Long reach with six transfers and delivery in 1.12 s after reset. No improved feeding claim.

From root run node walk/tentacle_toy/multi/test_grip_wave.mjs and node walk/tentacle_toy/multi/test_moving_grip.mjs. For node walk/tentacle_toy/multi/yield_probe.mjs --phase add --fresh or --reserved and repeat each with --far. Regression mode reads the original fixtures without overwriting them. Run python walk/tentacle_toy/multi/self_sense_browser.py.

Next try simultaneous competing receiver requests. Can oriented neighbouring fields favour the next loaded cup without the explicit tip preference? Test mirrored pressure ramps, equal neighbours, and a loaded tip with no further cup before routing it to suction.

