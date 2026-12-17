# Can another touch bring the rhythm back?

Start 5659f37e. Lookup for delayed touch duration found no matching part. Reuse touch-donors and the current perturbation in phase-window. Keep the 8 s checkpoint and all later inputs fixed except a single contact port. I predict steady contact beginning ten ticks after the interruption will bring the jet closer to the uninterrupted trajectory than a one-tick tap at the same time. If both jets become equally quiet, that is convergence without recovery. Compare each to the unaltered strong reference and check internal activity as well. Scan other delays as exploration.

## A correction to the interpretation

Run `node kraken/return-touch.mjs` from root on Node 22. [Script](../../kraken/return-touch.mjs), [results and traces](../../kraken/results/return-touch.json). Recreate the selected 20 ms touch on arm 5, segment 3 at tick 60 (9.20 s). Keep that strong jet command as reference. Apply the same one-tick -.09 current at cell 28 of lobe 5 as in the [timing experiment](0534-kraken-phase.md) at tick 95 (9.90 s). The two original traces and the immediate steady contact comparison reproduce the saved values within 1e-10. This is a fixed sensory replay in the isolated brain. No forces are applied.

In each pair give the identical second contact to the interrupted and uninterrupted runs. Early is their root mean square jet command difference over the first 100 ticks from tick 95. Late errors compare each branch to the original strong reference during the last 100 ticks (14 to 16 s). Lower is closer. Amplitude is the demeaned 1.875 Hz projection times two over that late window. Indices start at zero.

| Second contact on segment 3 | Early pair difference | Late intact error | Late interrupted error | Interrupted amplitude |
|---|---:|---:|---:|---:|
| None | .10445 | 0 | .34806 | .06029 |
| Held from tick 95 | .00578 | .3635 | .3635 | .0660 |
| Held from tick 105 | .11836 | .06629 | .37400 | .06754 |
| One tick at 105 | .10430 | .00029 | .34553 | .05890 |
| One tick at 97 | .01230 | .00039 | .00115 | .33671 |

My prediction failed. Immediate steady touch made both trajectories weak together. The small difference in the earlier report was real but did not mean the strong pulse survived. Delaying steady contact by 200 ms did worse than a brief tap and neither restored the original.

## A narrow exception

Scan 101 delays from 0 to 100 ticks with lengths of 1, 5, 25 or held through the end. Only one of these 404 choices on this port gave late interrupted error below .30. At tick 97 (9.94 s), 40 ms after the interruption, one sample restored nearly the entire reference pattern. Mean cell 25 across lobes also returned (late error .699 to .00229). Extending that tap to two ticks raised jet error to .37161. None of durations 2 through 12 recovered it. At tick 97 two of 62 then-quiet contact sites succeeded by the same criterion, adjacent segments 3 and 4 on arm 5. Segment 4 gave .00027 error. Both worked across five perturbation scales from .85 to 1.2 and the two equivalent currents from the saved neighbouring replies. This dose check reuses the selected trace.

## Which signal carried the rescue?

The segment 3 receptor (cell 3) sends delayed messages to cells 4, 20 and 25. At tick 98, take just the value arriving at cell 4 from the recovered replay and give it to the interrupted replay without the second tap. Error fell to .00099. Substituting the interrupted value in the rescued replay raised error to .34534. The same one-tick transfers to 20 or 25 alone failed to rescue. The signal going from 3 to 4 is inhibitory. This identifies a sufficient intervention in one recorded context. It establishes neither an adaptive response nor a universal timing rule.

What remains open is whether an actual physical contact can create the required short signal in a freely moving body, with pressure and joint feedback allowed to change. Check new trajectories before choosing any new sensitive moments. Keep the treatment and control separately anchored to the reference.
