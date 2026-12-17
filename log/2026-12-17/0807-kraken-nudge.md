# Does the beat make a nudge easier to feel?

Owner observation. The pulsing may be a feature disguised as a bug. Starting from 79e080bd, test a narrower idea before inferring a purpose. Does a real load on a freely moving arm produce a repeatable, phase-dependent change in its jet? Prediction before running. A push just as the jet turns on should change the next 240 ms of jet commands more than the same push half a cycle later. If arm mechanics alone explain it, the immediate joint-speed change should show a similar contrast. Test both directions on the recorded swimmer and a new food layout. The animal gets no hint that a push occurred. Any decoding is external.

Lookup for phase perturbation load found no matching shelf job. Reuse Sea, the earlier half-power crossing convention, the arm and segment from the touch replay, and the checkpoint control in free-test. No new animal policy.

## The prediction was backwards

Run `node kraken/nudge.mjs` from root on Node 22. [Code](../../kraken/nudge.mjs) and [results](../../kraken/results/nudge.json). Push the fourth link of arm six sideways relative to the starting heading with +3 or -3 N through ten 2 ms physics steps after the command. No artificial sensory input. Each zero-force restart reproduced all compared velocities, contact bits and jet commands. Record the RMS jet command change relative to that continuation for the next 12 ticks (240 ms).

After 8 seconds, take six intervals between upward half-power crossings and test four equally spaced phases rounded to ticks. Median over six starts and both signs per phase.

| Food rotation in radians | Start | Quarter | Half | Three quarters |
|---|---:|---:|---:|---:|
| Original | .000225 | .000157 | .001971 | .003418 |
| +.37 raw | .000225 | .000341 | .000908 | .001077 |
| +.37 grouped | .000238 | .000200 | .004450 | .001084 |
| -.27 | .000256 | .000353 | .001969 | .002717 |

Midpoint exceeded onset in all 36 matched comparisons using the first, third and fourth rows. The +.37 layout had double crossings five or six ticks apart. After seeing this, skip crossings within 18 ticks of the last retained one. All 12 raw comparisons in that layout also agree. The -.27 layout was added after the initial run. Same genome throughout.

The immediate RMS joint speed change was slightly smaller at midpoint than onset in all three layouts. Original .00716 vs .00752 rad/s. No binary contact changed within the window in the original or -.27 layout. Contact changed in 10 of 12 grouped midpoint trials at +.37.

## Which signal carries the first reply?

Copy the field state just before its first update after the load. Give it measured senses and substitute only the indicated unperturbed reading. This is a one-step replay. The full response above is closed loop. Median absolute jet-command differences in the original swim follow.

| Phase | Observed | Replace turn | Replace effort | Both |
|---|---:|---:|---:|---:|
| Start | .000239 | .000002 | .000236 | 0 |
| Half | .005299 | .005425 | .000127 | 0 |
| Three quarters | .011271 | .011367 | .000095 | 0 |

All three layouts show the same ordering at onset and halfway. These signals feed cells 25 and 27 directly. The supplied jet readout measures their absolute difference. In all 144 trials using grouped cycles the sign of the first command change matched push direction relative to a paired reference. We have no evidence the animal has that reference. Changes are small. Test whether a receiver inside the field can distinguish an external load from ordinary movement, or whether the response reduces the disturbance, before claiming a benefit.
