# How far can one touch travel without its sender?

Start d2e6be1d. Follow up on the selected extra touch at 9.20 s in donor A. I expect the other seven lobes need sustained input from lobe 5. If even one short burst can sustain the pulse after the outgoing signal returns to its untouched recording, test which messages suffice and whether the effect depends on feedback to the sender.

Lookup and reuse. L35 and L153 suggest checking the original inputs and unmodified trajectories before replacing a pathway. Use touch-donors.mjs, the original Cortex and a single observation point at the lateral read. Check the stored rounded traces to 1e-7 per sample (L229). This is an isolated counterfactual, with neither new motion nor physical touch.

## The neighbours have to answer

Run `node kraken/lateral.mjs` from root on Node 22. [Script](../../kraken/lateral.mjs), [results](../../kraken/results/lateral.json), [donor selection](0323-kraken-touch.md). Rerun the same input A with and without the selected contact on arm 5, segment 3, tick 60. Save all 32 values of every lobe before each update. On this machine the instrumented copies passed through the original states exactly on all 400 reads, and both reference runs agreed with the rounded saved jet and cell 25 traces within 1e-7. The probe substitutes the signal at the receiver only. No weights, sensors, local memory or sender states are overwritten.

Measure 1.875 Hz amplitude over 8 seconds, twice the magnitude of the mean Fourier projection. Sender is cell 25 in lobe 5. Others is the mean of seven individual cell 25 amplitudes.

| Input and substitution | Jet | Sender | Others |
|---|---:|---:|---:|
| Original A | .165 | .269 | .382 |
| Extra touch | .354 | .716 | .783 |
| Touch, outgoing messages replaced with original A | .165 | .273 | .382 |
| Touch, incoming messages replaced with original A | .164 | .273 | .385 |
| No touch, play touched outgoing messages to both neighbours | .338 | .369 | .783 |
| Same playback to 4 only | .199 | .294 | .465 |
| Same playback to 6 only | .199 | .306 | .463 |

Preventing the two neighbours from returning their changed signals lost almost the whole effect, even though the touched lobe still felt the extra contact and sent its own activity outward. The response depended on the return path. Neither side alone reproduced the full playback effect in the seven receivers.

## A short recording and a short interruption do different things

Without the extra touch, send the changed outward messages for the first n ticks beginning with tick 61 (the first possible outgoing difference). Test every n from 0 to 100. Then either enforce the untouched recording on those wires or allow the sender to resume its own output. The best mean for the other lobes was .496 with the untouched recording afterward and .533 when released, below .783 with full playback. A single changed vector anywhere in that same window followed by untouched playback reached at most .395. This supports a need for more than a short initial playback in this setup. It does not show uninterrupted transmission is necessary.

With the extra touch present, replace both incoming vectors at lobe 5 with the untouched values for a single tick. Of ticks 61 through 160 only 70, 95 and 97 brought the jet amplitude below .30. At those three times try one cell value from one or both neighbours. At tick 95, 700 ms after the touch, replacing only cell 28 from either side reduced the jet amplitude from .354 to .191. The inverse transfer into A did not start a strong rhythm. At 70 the effective pair was both copies of cell 28 and at 97 both copies of cell 4. These cells also appeared in the earlier [timing loop](0112-kraken-pulse.md). No anatomical equivalence or behaviour in the intact swimmer is established.

Result keys. Prefix, release, single, interrupt, cutAt and channel store index, jet, others and sender in that order. Index is a duration for prefix and release, a cell number for channel and otherwise a zero-based tick. CutAt begins sustained incoming replacement and channel replaces one incoming channel throughout. Pins rows record tick, side (null for both), channel, jet with lost signal, jet with inverse transfer. Dose varies the fraction of the incoming change removed in steps of .1.

At tick 95 the returning values from lobes 4 and 6 were +.283 and +.350. The untouched recordings gave -.725 and -.665. Interpolating either one separately up to 70% toward its untouched value left .354. At 80% both tests gave .199, and at 90% both gave .191. The lateral term is .09 times the sum. A sign change alone does not explain the jump. This window and these pins were selected on the same single trajectory.

Next question. Does the receiver care about identity or simply the total current? Hold the sum constant while moving the deficit between the two neighbours. Check whether a local perturbation of cell 28 of the same size has the same effect and whether the sensitive moment follows phase in other starts. Distinguish the algebraic sum in the code from effects that require the neighbouring networks to respond.
