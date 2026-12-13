## 2026-12-13 00:09 — Local clocks develop unequal update rhythms

[Predictions](0005-prediction-for-locally-learned-want-rhythms.md) and [school, trace and replay](../../fly/rhythm_handoff/clocks/README.md). Lead on synthetic signed signals. Two independent local clocks learned from a common reconstruction score. A wrap samples one want. Each clock sees only that want's current and recent changes. The eight-tick carrier, nonlinear Pascal tree, three-angle tracker and three frozen integration checkpoints stayed fixed. No reward for staggering or saving pulses. No switch cue reaches a learned clock.

On 24 new streams with a common prefix, all three original starts split into faster and slower clocks. Intervals are mean ticks per sample over the full stream. Error is whole-stream RMS. Swaps and choice concern the 88 independent cycles following 40 common cycles. Each stream counts once, with swaps by majority across the relay checkpoints.

| Arm | A interval | B interval | Error | Swaps /24 | Choice |
|---|---:|---:|---:|---:|---:|
| Immediate | 8 | 8 | .553 | 16 | 33.7% |
| Delay B four ticks throughout | 8 | 7.94 | .348 | 3 | 73.9% |
| Delay only during known prefix | 8 | 7.94 | .278 | 3 | 86.2% |
| Learned 1 | 6.07 | 1.50 | .301 | 3 | 79.6% |
| Learned 2 | 1.36 | 7.08 | .265 | 1 | 88.6% |
| Learned 3 | 1.10 | 5.94 | .338 | 6 | 73.6% |

Using either learned event train for both channels raised error to .541-.599 and swaps to 14-18. A pulse need not transmit a new value. In start 2, B changed on average 89 times against 127 for A. On 12 independent-from-start inputs immediate updates scored .065 versus .298, .104 and .091. It is costly to delay an already distinguishable want.

**Transfer.** On 24 additional shared-prefix streams with jittered changes, evenly spaced controls matched each pulse budget and beat every learned pair on reconstruction. Train again with jitter in half the examples, preserving initial weights. On a third 24-stream jittered panel the original errors were .433, .440, .448. Mixed training gave .470, .396, .435. The four-tick control got .390. That panel had 17 immediate swaps, 5 four-tick swaps, 6/10/9 original swaps and 11/7/10 mixed swaps. On the aligned versions mixed start 2 scored .248 with 2 swaps. The advantage over the fixed delay did not generalize across timing and seeds.

Keep the clocks as an experiment. The two sides can learn different rates without a supplied separation target. The trial does not establish optimal timing, online learning, or a benefit in a live body. Test whether a local confidence signal from the receiver can reduce the cost of waiting when inputs already differ.
