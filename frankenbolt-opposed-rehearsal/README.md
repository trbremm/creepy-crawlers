# Can he learn the continuation and keep D?

[Prediction](../log/2026-12-16/0000-t1-oriented-rehearsal.md) | [Reader](../mendel/oriented_rehearsal.py) | [Tissue](../volumes/oriented_rehearsal.py) | [Experiment](../pandora/oriented_rehearsal.py) | [All scores](results.json) | [Two misses](misses.json)

The established teaching matrix starts as common displacement with zero bending. Each internally generated association changes displacement and signed bending by equal and opposite amounts. Their sum recovers teaching and their difference carries rehearsal. This uses two matrix components. The teaching matrix changed by at most 6.1e-18 per entry. Flipping the write and read orientations together restored every tested contact vector exactly.

The replay uses the same eight imagined labels as the earlier shared-link trial. The two faces mix continuously, with rehearsal fraction 1/(1+(teaching projection norm/0.375)^4). The half point is half the inherited write rate. The reader has no step counter or D marker. Across the 66 originally correct chains the median rehearsal fraction was about 6% on the three taught transitions and 99% immediately after them. This separation is designed. The signal strengths come from the learned associations.

## One A cue after clearing activity

96 isolated simulated chains. These counts use the 66 that previously reproduced the taught order. Success requires exact nearest-vector labels, with the eight-label comparison starting at output four even if the earlier prefix changed.

| Readout | D third | Whole taught order | All eight imagined labels | Both sequences |
|---|---:|---:|---:|---:|
| Teaching only | 66 | 66 | 19 | 19 |
| Shared writes, equivalent to rehearsal face | 53 | 46 | 43 | 34 |
| Equal blend | 61 | 56 | 42 | 38 |
| Quarter rehearsal | 63 | 61 | 34 | 32 |
| Strength-dependent overlap | 64 | 63 | 38 | 37 |
| Reversed read | 53 | 46 | 44 | 34 |

From a separate disturbed start at D, the overlap reduced continuous mean key error against the generated sequence in 60/66 cases versus teaching alone. Median error fell from 0.4825 to 0.1151. All 37 joint successes also improved on this probe. Equal blending had one more joint success than the adaptive readout. A weak fixed blend also preserved most prefixes. These data do not establish an overall winner or unique benefit over weaker writes.

## Where the old wandering pair went

Seed 11, window 1. Shared writes produced A B C A and A C B B. Oriented overlap recovered A B C D followed by C A A A A A C D and A C B D followed by eight Bs. Each kept D, neither reproduced the entire eight-label imagined continuation.

The [diagnostic](../pandora/rehearsal_misses.py) scaled only the rehearsal contribution during the three taught transitions, after the main run. Seed 29, window 10 lost D at 1.77% rehearsal weight on the last transition alone. Seed 47, window 10 retained D when any single transition was mixed alone but lost it when mixed throughout. The stored teaching matrix survived both misses. Readout interference remains.

All 96 trials replayed exactly. Overlapping windows, previously explored histories, no new physical BOLT movement.

    python -m pandora verify frankenbolt-opposed-rehearsal
    python -m pandora.rehearsal_misses
