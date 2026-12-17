## 2026-12-17 08:24 — Can the time axis carry an occasional pulse?

Prediction before running. Composability. Lookup L233 suggests four slices fed
at one end. Combine the [arrow](https://github.com/trbremm/creepy-crawlers/commit/86a9db13)
with the [pulse test](https://github.com/trbremm/creepy-crawlers/commit/c6bc3a54)
at a822c0ab. The arrow used all 600 sites for reading and normalized at
the inlet. The pulse test read 300 and normalized across the volume.
Keep the pulse convention, then check both reader sizes and halve inlet
amplitude to check concentration. Expect four forward slices to beat flat
on the previous pulse at 16 ticks under simultaneous fast input, including
against flat with exactly the same inlet. If matched flat ties or wins,
withdraw the explanation by forward wiring. Check the cost on fast recall.

Follow-up after seven arms. The prediction failed. Halving end drive lifted
the 300-site arrow's lag-16 score from .070 to .193. Lookup L237 points
back to the slow leak tradeoff. I suspect the incoming pulse masks the old
one at readout. Halve only pulses versus only fast input, after normalization.
I expect halving pulses to help more. This manipulation changes both writing
and interference. Also run distributed half drive and the published .3 leak.

Second prediction failed too. Arrow lag-16 was .238 with fast input halved,
.045 with pulse halved. Flat at half overall amplitude reached .367 and fast
capacity 13.07. Freeze the comparison on fresh seeds 81–83. Predict flat half
beats original flat on both measures on each seed, beats arrow half on
lag-16, and still loses to the .3 leak at lag 32. Include flat with only
fast input halved to see whether the gain transfers across layouts.

### The two original baselines

I replayed the flat and four-slice one-stream curves from
[arrow.json](../../chorus-arrow/arrow.json) with the board recipe in
[pandora.chorus_arrow.one](../../pandora/chorus_arrow.py) and
`volumes.chorus_arrow.measure`. Maximum absolute curve difference 5.4e-11,
seeds 71–73. Reach counts were 17/17/18 and 29/23/27. The combined
[experiment](../../pandora/chorus_pulse_axis.py) checks flat and .3 leak
against the original slow study within 1e-7 on both capacities for each
seed 61–63. Run `python -m pandora.chorus_pulse_axis` from the root.

### Where the advantage changed

600 points, gain 1.5, 9,000 ticks each for fit and fresh test. A random sign
each tick plus a one-tick signed pulse every 16 ticks at four times the
amplitude. Use the same stream draws, ports and noise within each seed.
Normalize the combined drive across the volume to SD .6 before optional
attenuation. End drive uses 150 sites. Half drive reduces SD to .3.
A linear reader sees 300 fixed sites. Fast sums squared correlations at
delays 1–20. Pulse columns give squared correlation on the sparse signal
across ticks. Sign accuracy asks only at the 542 pulse arrivals after
warmup whether the previous pulse was positive or negative. It assumes
the timing is known. Reader training uses the original circular targets,
evaluation drops the wrapped prefix. No reader acts on the volume.

| Seeds 61–63, mean | Fast | Pulse 16 ticks | Pulse 32 ticks | Sign at 16 |
|---|---:|---:|---:|---:|
| Flat, all sites driven | 10.19 | .116 | .002 | 76.6% |
| Flat, end | 13.91 | .078 | .002 | 75.9% |
| Forward, end | 13.84 | .070 | .001 | 73.9% |
| Forward, end, half fast | 12.88 | .238 | .004 | 94.4% |
| Forward, end, half pulse | 14.17 | .045 | .001 | 67.9% |
| Forward, end, half both | 13.40 | .193 | .003 | 91.7% |
| Flat, all sites, half both | 13.07 | .367 | .009 | 98.5% |
| Flat, all sites, .3 leak | 4.45 | .393 | .111 | 99.4% |

[All rows](../../chorus-arrow/pulse.json). The two-way sliced board kept
every original weight on these three geometries, so its agreement with
flat end drive is one control counted once. Reading all 600 sites also
favoured flat half over forward half for the pulse (.548 versus .253).
Increasing reader size changes the answer's magnitude. A sign available
at a known moment says little about locating the event or recovering
a sequence. Neither the interference mechanism nor saturation is isolated.

### What survived fresh seeds

[Seeds 81–83](../../chorus-arrow/pulse-fresh.json), same measures and 300 sites.

| Layout and change | Fast | Pulse 16 | Pulse 32 | Sign at 16 |
|---|---:|---:|---:|---:|
| Flat unchanged | 10.44 | .195 | .005 | 77.4% |
| Flat half both | 13.30 | .387 | .040 | 97.1% |
| Flat half fast only | 11.25 | .615 | .051 | 99.1% |
| Forward half both | 13.25 | .295 | .015 | 89.2% |
| Flat .3 leak | 4.61 | .431 | .162 | 99.6% |

Seed 82 broke both 16-tick predictions. Flat half scored .444, below
unchanged .462 and forward half .581. The other two seeds supported both.
At 32 ticks the leak beat flat half on all three seeds. Halving only fast
input on flat improved both fast and 16-tick scores over unchanged on all
three. This last comparison was exploratory. Change drive before buying more
tissue. Next vary only the intervening fast samples between two identical
pulse events to separate write quality from interference during storage.

### Other connections to keep distinct

The [free-roll branch](https://github.com/trbremm/creepy-crawlers/commit/c8ce7a31)
reports that copies finished closest to the donor on 24/24 bearings, yet the
195° case had final commands 90° apart. Pair that case with the
[material law](../../frankenbolt-material/README.md) from 5975521f. Compare
the first divergent sign with the first divergent motor input before trying
to protect the latches. This is branch evidence outside this replay.

The [valve](../../chorus-valve/README.md) and [time axis](../../chorus-arrow/README.md)
both separate direction from arrival. Here the two-way control and flat
end drive were identical. A future valve test should match inlet and measured
arrival times before attributing memory to the share of one-way edges.
