# Does message strength explain Kraken's paired taps?

Prediction before running, codex:card609, #609, 3c8147efb855917dd2a4b17f263e5cb203a5a8e0.
Lookup kraken lateral returned L231. Reuse tip-pairing's four masks,
tip-replay's sender clamp and Cajal's distinction between displacement and
readout. Intervenability suggests scaling only each sender's solo change
from silence, leaving its timing and cell pattern intact. I expect the gap
between paired tip and inward ratios to shrink at common RMS. Persistence
at both the weakest and strongest of the four signals would count against
size alone. Compare independent unscaled streams with natural pairs to
check feedback, replay the original recordings and swap the streams.
Repeat six cycles on new food rotations +.19, -.43 and +.61 radians.
These are fixed replays from swimmers, with no change to the animal.

Protocol amendment before collecting remaining ratios. Rotation -.43 failed
the seven-rise requirement through tick 3999. Preserve failed cycle selection
and use the original absolute time window for any such layout, reporting
it separately. Check medians and ratios of means after the surprising +.19
weak-pair increase. Lookup kraken weak ratio found no specific lesson.

## Procedure

From the repository root with Node 22.17.1 run
`node kraken/tip-match.mjs`, then `node kraken/tip-match-summary.mjs`.
The [distances](../../kraken/results/tip-match.json) include all four
contrasts by tick, side and endpoint. The original tip-pairing.json contains
distances. Regenerate the underlying histories from the unchanged seed 11
birth graph and Sea. Running node kraken/tip-pairing.mjs first reproduced
the saved JSON exactly apart from line endings. Both new scripts also
check all 640 original rows.

Only tape collection swims freely. Reset each food layout, select six
cycles by relative-phase's jet rule after 400 ticks, skip starts with
any target already touched. At each eligible start clone Cortex, replay
ten fixed sensory frames, and add either, both or neither touch on frame
one. Arms 5 and 7 send to arm 6. Site 7 is the tip and 6 is one step in.
Natural replay allows recurrent interactions. For each of its nine
distinct trials also replay the two actual incoming histories with no tap.

For independent playback, take each sender's 10 x 32 pre-update activity
from its own solo trial. Subtract that sender's no-tap recording. Scale
the entire difference by one positive factor and add its baseline back.
Use unit gain or target the smallest or largest RMS among the four solo
differences at that start. All cells share the same .09 lateral weight.
Leave inactive streams at baseline. Clamp both rows before every update,
including the unchanged first frame. Swap whole streams to check the
symmetric join. This is an external probe. High gain may supply values
outside the natural activity range. No genome change, training or new
controller. Equal RMS preserves differences in timing and cell pattern.

Divide RMS(both minus partner) by RMS(solo minus neither), per side
and start. Compare across time for each cell, all 32 cells together,
and the eight requested torques separately. Average ratios equally.
A ratio below one means a smaller marginal response with the other
touch present. It need not mean a smaller total. Exclude zero source
starts from matching and leave undefined endpoint ratios out of means.

## Results (lead)

Mean marginal / solo requested torque. Each pair of columns compares
tips with both taps moved one site inward at the same sender strength.

| Food rotation | Starts | Low tips | Low inward | High tips | High inward |
|---|---:|---:|---:|---:|---:|
| Original |160|.6410|1.0021|.4436|.9400|
| +.19 |105|1.8723|1.0989|.5293|1.3224|
| -.43 absolute ticks 418-577 |160|.5712|.9933|.4482|.9354|
| +.61 |160|.5983|.9945|.4474|.9329|

Original natural tips gave .4418 (fixed original timing, distinct from
the earlier .444 live average across offsets), independent unit gain
.4419. Both inward gave 1.0001 either way. Mixed 76 and 67 gave .9995
and .9996 at low gain targets and .9975 and .9983 at high targets.
The gap narrowed but remained. All 1170 high tip comparisons fell
below one. Weak tips reversed at +.19 in 174/210 comparisons (median
2.0501, ratio of means 2.0417). Even with solo responses down to
.00000703, a few small denominators cannot explain the median.

At original low and high targets the tip ratios at cell 7 were .9990
and .9852, at cell 6 .6082 and .3754, and across the field .6431 and
.4432. The difference is already visible before motor subtraction.
At +.19 low, cell 7 stayed near unity (.9989) while cell 6 reached
2.1908. Inward-only solo taps never moved cell 7 (undefined ratio).
The birth graph sends 7 through 5 to 6 and also to 8. Cell 6 has no
outgoing local edge. That asymmetry suggests a path to test by holding
the timing fixed and moving the same waveform across cells.

No zero source or torque denominators. Maximum relative RMS error
5.11e-14. All 5265 identity and 14040 exchange comparisons gave zero
maximum difference. Thus identical streams carry no side preference.
Equal overall strength alone does not erase site effects. This experiment
cannot separate timing from cell routing or establish a universal sign.
The starts overlap, the three new swims share one graph and the targets
vary by start. No claim about live responses, learning or benefit.
Independent review remains open in the verification pool.
