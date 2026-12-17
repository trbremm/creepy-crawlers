# Which environmental conditions does HighLife memory require?

Owner: This could be the key to our multiscale growth dynamics! Bring it to the council, all focus on this
Owner: Maybe the rules of the high life are a way to encode needs enforced by the environment

Council #252, prediction before running at 4abcd1d0. Lookup L204 and
Oppenheimer: use the [aligned ring](2247-turing-supermemory.md), its
independent reference and [address check](2253-turing-ring-compression.md).
A need here means a necessary condition for an observed function. No
reward or intention assumed. Hold all 255 nonblank recurring messages
fixed. Predict that removing six-neighbour births breaks exact memory
even if some cells remain. Remove survival at two or three separately.
A dormant clause should change nothing. If one missed opportunity for
six-neighbour birth breaks recurrence, vary the time of that intervention.
Also hold the rule fixed and change the demand from keeping some live
cells to keeping the exact original arrangement. A different score
alone cannot stand for an environmental effect.

## Council result

[Reference experiment](../../playground/highlife/environment.cjs) and
[results](../../playground/highlife/environment.json). Node 22 from root:
`node playground/highlife/memory-proof.cjs`,
`node playground/highlife/environment.cjs`,
`node playground/highlife/environment-live.cjs`.
The original proof still passes. The host vetoes only specified events
after each proposed step. No policy, selection or reward. Alive means
any live cell at tick 96. Exact requires every original position.

| Veto throughout | Alive /255 | Exact /255 |
| --- | ---: | ---: |
| None or inactive survival at seven | 255 | 255 |
| Birth with six neighbours | 255 | 0 |
| Survival with two | 0 | 0 |
| Survival with three | 0 | 0 |

Single-update birth veto, numbered 1 to 12 (JSON index plus one):
updates 2 and 11 left 225 boards nonempty and none exact. Update 4
left all blank. Update 9 blocked 384 births across 198 affected starts
and all 255 boards were exact. The other eight opportunities did not
touch the boards. Timing and local context both change here.

[Live control](../../playground/highlife/environment-live.cjs) and
[trace](../../playground/highlife/environment-live.json). Select the first
start with an effective ninth veto (mask 272 in the script's ordering).
The same frozen seed 11 colony supplies every proposed tick. The external
veto removes two births at update 9. The 32 remaining cells differ from
34 on the baseline, then both reach the identical 32 cells at 10.
Denying four births at 4 instead emptied the board at 11. After observing
the count difference, remove just two of those four in every possible
way. All six missed the memory at 96, four went blank, two retained
24 cells but differed from baseline at 24 positions. This rules out
a simple count-only explanation for this start. It does not separate
phase from spatial context. The 255-board sweep uses the scalar reference.

The environment can make a local event necessary for the higher-level
function even when life persists without it. Identical trajectories can
pass a population test and fail an address test. The choice of demand
is ours. No evidence that the ring recognizes a need or that evolution
selected the rule. Next keep local physics fixed and make persistence
of a lineage depend on delivery to a location. Swap the location and
compare with a matched world where delivery has no consequence.
