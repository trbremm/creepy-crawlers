# Where does hidden pressure change the next lesson?

Prediction before running. Reuse L231, the Historian [swap witness](../2026-12-17/2157-swap-witness.md) and [carryover](0241-kraken-pressure-carryover.md) seed 105. Lookup and Pandora growth offered no closer frozen feedback test. The two starting histories differ in many magnitudes. Here start with the tree-first state alone and replace only zero-based left leaf 10 by its crossings-first value. Probe the same 376 crossings-first lessons and persistent corrupt teacher. Compare decisions, stored signs and feedback at each lesson, then the original 193 held-out tests. Freeze each observed reward sequence in turn and replay both starts on that identical tape. Verify diagonal replays. Also interpolate the leaf pressure at sixteenths of the difference with normal feedback. No changes inside the learner.

Prediction. The first different training decision must follow a difference in pressure before feedback separates. I expect at least some of the final 73 held-out differences to survive both common reward streams, and an abrupt transition in the magnitude sweep. If either replay erases the difference it argues against a purely internal account. Freezing outcomes can make them inconsistent with choice. This tests matching inlet pulses, not equivalent teacher meaning.

Prediction after the first replay. At lesson 43, left 10 meets right 15 (flat 31). At 65, left 13 meets right 15. The first different training decision is 67 on (12,15), despite a transient stored sign difference at 55 on leaf 10. I predict exchanging only 31 just before 65 will transfer decision 67 in both directions. Exchanging only 10 then should fail. Check the same swaps just after 43 and score the later held-out panel independently. Evaluate smaller offsets either side of the tree-first magnitude to see whether its better result is a narrow endpoint effect.

## Results

[Raw tapes, scores, trace and interventions](../../kraken/results/grove-v1/feedback.json). A and B here share the entire starting pressure vector except leaf 10. A stores -0.932522, B stores -1.888270. Each shared pass contains the same 16 truthful crossings then the 31 original examples with the persistent false bridge. At lesson 8 on (10,1) their training outputs already differ in magnitude. At 43 on (10,15) the outputs are +0.022512 and +1.008467, with matching positive reward. The first stored sign difference at a lesson boundary is on 10 after 55. It disappears before 65. At 65 on (13,15), left 13 and right 15 diverge in stored sign. At 67 on (12,15), training choices finally split at +1.014787 versus -0.091719. Reward differs on 74 of 376 lessons.

| Feedback during continuation | A errors | B errors | Disagreements on 193 unseen tests |
|---|---:|---:|---:|
| Adaptive teacher | 28 | 91 | 73 |
| A pulses to both | 28 | 67 | 43 |
| B pulses to both | 75 | 91 | 18 |

Both matched replays reproduced all steps of their own source. Giving both starts the same pulses leaves a measurable history effect. The choice at the time of receipt still gates the returning pressure. The counts do not divide the original 73 items into causal shares.

### A second address can switch the first decision

Swap only right 15 (flat 31) immediately after 43 or after 64. Both timings reversed the choice at 67 in both directions. Swapping left 10 then never changed that choice. It could still affect a later one, first at 90 or 112 depending on direction. Right 15 alone transferred A's final vector into B, but the opposite transfer landed at 60 errors, differing from A on 36 probes and B on 45. This third outcome separates switching the first choice from transferring an entire trajectory. No unique causal chain established.

All 16 nonzero interpolation steps from A to B matched B's final vector, starting at an offset of about -0.05973. All 16 finer offsets from A (both signs, absolute sizes 0.00001 through 0.03) matched A. Every tested magnitude preserved all 256 initial unit-pulse decisions. These samples bracket a change and cannot establish a single sharp threshold.

Run from repository root with the archived genomes.

    python -m cajal.grove_feedback

The prior carryover panel reproduced byte for byte. The follow-up repeated the original results before adding the smaller offsets and intermediate swaps. This remains a selected simulation in fixed branching tissue. No live body, physical fluid, or new learned rule.

Next isolate how the (10,15) lesson writes the future choice into right 15. Exchange only the returning wave on that one write, with sham and neighboring-time controls. Check the first decision and later outcomes separately. Test whether the choice can be routed to a matched physical fork without adding a motor rule.
