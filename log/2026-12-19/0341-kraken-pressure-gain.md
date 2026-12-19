# Can the weaker pressure signal steer posture C?

Prediction before running. Reuse [wave forks](0321-kraken-pressure-wave.md) from recipient zero, sham (+1.620) and exchange (-0.146). The Historian [swap witness](../2026-12-17/2157-swap-witness.md) motivates keeping pressure histories fixed while reversing only their coupling. L231 suggests scoring first contacts separately. Lookup found no closer posture method. Pandora's storage-pressure route is unrelated.

Vary the eye gain experimentally across 0, 4 (native), 8, 16 and -16. Keep the v15 learner, pressure states, angle, radius, placement, cue, host reserve and contact criterion fixed. Repeat at 114, 124 and 134 ticks before food, all three archived postures. Require identical pre-offer poses within each host and onset. Count a reversal only if both histories touch their respective sides after onset and hold 25 ticks, reversing the expected signs at negative gain. Instant touches and misses fail. Check gain zero against the previous cut and gain four against the prior live panel at 124.

I predict gain 16 will restore C's negative reach at 124 while retaining A's reversal. Reversing gain should exchange the two contacts if visual modulation controls the reach. B's instant contacts should persist there. I expect at least one failure at adjacent onsets because gain cannot restore clearance. These exploratory interventions change a diagnostic receptor coefficient only and never issue motor commands.

Prediction after seeing the early failures. At 114, A and B touch negative first but hold for just two ticks on positive cues. C resists the weaker cue until gain increases. Check full 110-tick contact records in all three hosts at this onset with gains 0, 4, 8 and -16. Predict the two-tick holds are followed by contact on the other side in A or B and that gain reversal exchanges which history shows this. Require a later uninterrupted 25 ticks of target contact without simultaneous opposite contact. Keep the original first-contact rule unchanged. This secondary measure was selected after seeing the short holds.

## Results

[Phone chart](../../kraken/results/wave-v1/gain.png) and [raw trials](../../kraken/results/wave-v1). Data files gain0 through gain2 correspond to A through C. Each cell below counts paired reversals out of three postures.

| Food onset | Gain 0 | Native 4 | 8 | 16 | Reversed -16 |
|---|---:|---:|---:|---:|---:|
| 114 | 0 | 0 | 1 | 1 | 1 |
| 124 | 0 | 1 | 2 | 2 | 2 |
| 134 | 0 | 2 | 3 | 3 | 3 |

On C at 124 the weaker pulse left terminal pressure at -0.1464. Changing only receptor gain from 4 to 8 moved the signed opening from -0.527 to -0.825. First contact switched from positive after 36 ticks to negative after 58. The stronger positive signal still reached positive at 25. C reversed at every onset with gains 8 and 16. At -16 the physical sides exchanged in all six successful positive-16 pairs. Gain zero produced identical paired contacts. At 134 even B reversed at native gain. B's step-zero collisions persisted at 124 across all gains. All paired pre-offer poses and velocities matched within each posture and onset. Terminal pressures were invariant to gain. Timing also changes posture, clearance and terminal decay.

### A release without a new reach

The secondary prediction failed. At 114, A and B initially contacted negative at offsets 6 and 2. At native gain with the positive signal, each released after two ticks and never contacted the other side in the 110-tick observation. With the negative signal both retained negative contact through the end, sometimes touching both in B. At zero gain they retained negative for 22 and 43 ticks respectively regardless of history. Reversing gain exchanged the brief and sustained contacts. Signal-dependent release is consistent with the body moving away. There is no evidence here of deliberate rejection or a successful redirection. Extended traces encode neither, negative only, positive only and both as digits 0 through 3. The starting offset of the first exclusive 25-tick target hold is -1 if absent or no target is defined.

### Limits and replay

These 90 simulated trials reuse one selected memory pair, three postures and three delays. The later onset and doubled gain are experimental conditions, not learned settings. The creature received no extra decision rule or motor commands. The second run including the extended traces reproduced all three first-contact files byte for byte. Native and zero gain at 124 match the archived active and blinded v15 results respectively. The chart uses Pillow and Windows Segoe UI.

    node kraken/routes.mjs kraken/results/wave-v1 waveGain 0
    node kraken/routes.mjs kraken/results/wave-v1 waveGain 1
    node kraken/routes.mjs kraken/results/wave-v1 waveGain 2
    python cajal/grove_gain_plot.py

Next test the single-wave timing result in fresh worlds before tuning any further. For the physical fork isolate pressure change after contact by matching all preceding motor commands and cutting the aperture only from contact onward.
