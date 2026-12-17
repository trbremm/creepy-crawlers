# Where do two touches stop adding?

Starting at 3c8147ef. Prediction before measuring. Lookup on kraken paired saturation gave L231. Reuse tip-pairing's 160 starts and tip-replay's sender clamp to separate returning activity from local response. Cell 7 receives the two tips directly. Expect a small departure from addition there, then larger compression in 5 and 6 along the high gain 7 to 5 to 6 path. I expect matched tip pulses to lose more influence than equally large pulses entering cell 6. A tie across paths would favour signal size alone. Test both a single identical increment and whole outgoing recordings scaled to a common norm. Use the original sensory replay and unmodified Cortex.

## Trace

Run `node kraken/cell-trace.mjs` from the root with Node 22. Uses the committed rises in relative-phase.json and checks both original tip contributions against tip-pairing.json to 1e-12. [Data](../../kraken/results/cell-trace.json) includes the four traces at tick 573, per-cell RMS across starts and motor summaries. Serve docs over HTTP and open kraken/phase.html#trace for the [example](../../kraken/results/cell-trace.png).

Seed 11, original food layout. Replay the senses at all 160 overlapping starts from six beats. Arms 5 and 7 flank arm 6. At each start run neither, left, right and both. Natural injects one tick of tip touch and lets the brain respond. Raw replays the baseline outgoing rows of both senders plus each stimulated sender's own solo change, blocking new replies from the receiver. Matched scales each such change down to the smallest Euclidean norm among four recordings at that start (two senders times two sites, 32 cells times ten updates, mean target .611). This matches total size, leaving waveform differences. For identical probes add a single negative increment of .1, .4 or .8 to each selected baseline sender channel at update 2, the usual arrival time. These algebraic probes bypass the sender's output bounds. Neither genome nor weights change.

At every receiving cell and update compute both minus left minus right plus neither. This is the departure from addition. First means absolute value above 1e-10. Peak means largest absolute value over 320 cell and time pairs. For both original and matched tips the first was cell 7 at update 2 and the peak was cell 6 at update 4 in all 160 starts. Each update is 20 ms. The two signals enter through a linear sum. The local tanh introduces a small error. Cell 7 excites 5 with effective weight about 5.3 and 5 inhibits 6 with weight about -3.8, each with a one-update delay. The recorded senders also contribute laterally at these stages.

| Cell and update | RMS departure, original | RMS departure, matched |
|---|---:|---:|
| 7 at 2 | .001020 | .0000305 |
| 5 at 3 | .17331 | .00737 |
| 6 at 4 | .95657 | .24698 |

Isolate local saturation using outputs o, x, y, z for neither, left, right and both. Calculate h = tanh(atanh(x) + atanh(y) - atanh(o)). This gives the output if inputs to this cell added exactly relative to baseline. The local term h - x - y + o and the inherited term z - h sum to the signed error before RMS. At matched cell 6 update 4 these terms have RMS .23904 and .00797. This decomposition depends on applying the local curve after adding solo input changes. It does not isolate a unique causal path. Cell 6 feeds torque .12 times (cell 6 minus cell 9). That command accounts for 99.91% of summed squared motor departures in the matched tip test.

## How much of one signal remains with the other present?

Mean ratio of marginal to solo RMS change over ten updates and eight requested torques, averaging both sides and starts. Values near one mean little change in size.

| Sender test | Both tips | Both one segment inward |
|---|---:|---:|
| Raw recordings | .442 | 1.000 |
| Matched recordings | .641 | 1.002 |
| Single .1 | .952 | .999 |
| Single .4 | .518 | .995 |
| Single .8 | .326 | .985 |

Matched mixed sites gave .9995 and .9996. The original recurrent tip result was .442. At tick 573 original cell 6 went from -.0217 to .9553 or .9537 alone and .9961 together. With the weaker matched signals it reached .5404 or .5525 and .8393 together. Entering directly at 6 skips the amplification along the tip route. Equal outgoing strength does not equalize the drive reaching cell 6. Strength and path both matter. Saturation explains much of the overlap here without assuming attention, redundancy detection or any benefit. These are command measurements on fixed senses from one birth. Next vary the gap between taps to measure recovery.
