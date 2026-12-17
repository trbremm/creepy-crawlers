# Can rhythm change influence with every wire intact?

Owner question. Can we change how much the lobes influence each other just by shifting their rhythms, without changing any of the wiring?

Starting at cc9c4afd. Prediction before measuring. I suspect lobes on the same beat transmit a small signal better than lobes half a beat apart. The rival is a receiver with a sensitive phase regardless of its neighbour. For each receiver time borrow the sender's history from each of eight offsets in the same beat, leaving all other history, expectations, sensory samples and weights as they were. Compare identical perturbations against each other inside each offset. Average over all times so every offset visits every receiver phase and uses the same set of sender states. Check whether a transient response reaches a motor request and whether the displaced rhythm persists.

Lookup for phase synchrony lateral suggested L231, L193 and L98. Reuse the sensitive cell 28 identified in the lateral tests, watch amplitude and timing separately and group double rises as in nudge.mjs. Use the actual Cortex without any runtime instrumentation or topology changes. This is a fixed sensory replay with a one-time state intervention. Test the original food arrangement and two rotated layouts.

## What moved and what stayed fixed

Run from the root with Node 22 in order.

1. `node kraken/relative-phase.mjs` for [one-time shifts](../../kraken/results/relative-phase.json) under recorded senses.
2. `node kraken/phase-tape.mjs` for [recorded senders](../../kraken/results/phase-tape.json).
3. `node kraken/phase-swim.mjs` for the [live physical test](../../kraken/results/phase-swim.json).
4. `node kraken/phase-summary.mjs` for cross-checks and [lab data](../../docs/kraken/phase-data.js). Serve docs over HTTP and open [Between beats](../../docs/kraken/phase.html).

One seed 11 swimmer. Record six cycles after eight seconds from upward jet crossings of .5, skipping new crossings for 18 ticks. For each tick of each cycle, restart the receiver at that exact time. Rotate the sender index through the same cycle by the nearest integer tick to the chosen fraction. The offset is measured against the original timing, not an assertion that the lobes had zero phase difference. Plus one quarter takes a later sample, wrapping inside the cycle. Three quarters is approximately a quarter behind. This uses saved samples, including later ones. It is an experimenter's intervention, not an ability the animal has learned.

The one-time reset replaces only the sender's three rows of delayed activity. It leaves local expectations, sensory samples at the start, every other lobe, the genome and all weights unchanged. Then let all lobes respond. In the fixed-senses variant use the original sensory sequence for everyone. In the swimming variant resume MuJoCo from the original body checkpoint with sensing, food and movement coupled. In the recorded-sender variant play ten consecutive output samples from the shifted start, letting the receiver evolve under original senses. This also fixes the sender's responses to feedback for those ten ticks. Each offset uses the same set of outgoing windows over the cycle. This last control isolates waveform timing, while the reset shifts a whole state that can include nonperiodic variation.

## A small probe through the same wire

On the first tick only, add +.001 or -.001 to the sender's most recent cell 28 output in paired copies. This is a numerical sensitivity probe, without clipping. Measure the RMS difference divided by .002 over the next ten updates (200 ms) at receiving cell 28 or over its arm's eight requested torques. The first update matches the local derivative .09 times one minus squared receiver output to 1e-8. A near-saturated receiver passes less change. For later ticks, activity propagates around the network. The reported gain includes those indirect paths. Unshifted controls reproduce the original jet, and the first-step gains agree between the fixed and live experiments. Repeated starts overlap. They are not independent animals.

## The aligned-beats prediction failed

Original food layout, fifth to sixth lobe (indices 4 to 5), arithmetic means across 160 paired start times. [Phone chart](../../kraken/results/between-beats.png).

| Sender offset | First tick | Fixed senses 200 ms | Recorded sender 200 ms | Swimming 200 ms | Swimming motor gain |
|---|---:|---:|---:|---:|---:|
| Original | .03591 | .04872 | .02072 | .06149 | .00707 |
| Quarter ahead | .03721 | .10180 | .01765 | .10697 | .01012 |
| Half beat | .03818 | .05949 | .03400 | .07120 | .00608 |
| Quarter behind | .03669 | .05959 | .02301 | .06126 | .00789 |

In the swimming test the quarter advance raised mean receiver gain by 74% and motor gain by 43%. Its receiver mean beat the original in each of six cycles, but only 85 of 160 individual starts improved. The median favoured a quarter behind (.05459 vs .03750 ahead and .02235 original). Large, brief replies matter. The best average shift depends on the measurement and the feedback paths. The original prediction did hold for mean swimming motor gain against a half shift.

The replay control favoured a half-cycle shift over original timing for mean receiver gain in all 54 combinations of three directions (4 to 5, 6 to 5, 5 to 4), three layouts (food rotations 0, .37, -.27 radians) and six cycles. Original 4 to 5, shifting only channel 28 gave .02646, shifting every other channel gave .02529 and shifting all gave .03400 against .02072. Thus even the unchanged channel's influence can change when other signals move. After the one-time half shift with fixed senses, sender cell 25's mean three-tick RMS difference from the original fell from .863 to .262 after 52 ticks in this pair. This is partial convergence, not proof of permanent phase locking.

These tests show changing effective influence, not information transfer in bits, purposeful routing or a survival benefit. Next change timing with a brief physical event, check whether relative phase moves and test a different recipient before looking for a useful behaviour. Keep the paired unperturbed reference.
