## 2026-12-12 10:42 — Tripod entry and early return both lose support

Ran the [early path test](1041-prediction-for-an-early-return-within-the.md) with three fresh velocity jitters and their physical reflections per arm. Direct entry from the quiet tuck passed 0/6. In seed 11, the future support hand landmark started 108 mm from the midpoint of the two knee hinges and was still 97 mm out at 1.20 s, when its joint targets called for the triple-support endpoint. The actual initialized tripod hand landmark was 32 mm out. The same-side rear region had already lost floor load by 1.10 s. The moving palm stayed in contact during the attempted transition.

Early return from the tripod maintained three contacts for .62 s in all six trials. It restored four supports briefly after touchdown, yet finished 0/6. In seed 11 the fourth palm landed between .62 and .70 s, while the forelimb that began as the sole front support moved only 3 mm outward. The opposite rear support was lost by 1.20 s, before the planted forelimb got back near the tuck stance. Neither arm shows that interpolating two statically feasible targets creates a reachable live movement. The result points to controlling contact relocation and load transfer in sequence. Floor friction is a candidate explanation for the delayed hand relocation and was not manipulated here.

[Raw trajectories and measured landmarks](../../biped/results/toddler_tripod_path_20261212.json).

