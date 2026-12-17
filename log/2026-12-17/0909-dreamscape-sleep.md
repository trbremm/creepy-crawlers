# Dreamscape · sleeping brains and failed pushes

"Do it" after the proposal to consolidate during sleep, test waking
individuality and capabilities and ask whether Yin detects ineffective
actions. Base e4eefb8c. L117 from sleep lookup and L238 favour checking
the moving body. Reuse the native return kernel, pending writes, Pandora
ring worker, twin and validated Mendel parents. Effort lookup L193 concerns
a clock, so use Yin's actual deficit and dose instead.

Prediction before testing. On the final three growth individuals compare
their uncompressed and sleeping copies for three successive 18-second rooms
(still, sand, crosswind, 201217-201219). Sleep is an externally scheduled
pause, with no simulation time or sensory input. Keep all pending traces.
Expect identical quantized commands and forecast RMS within 1% in each
room. Test forecast benefit against the within-path uncorrected baseline.
On common packets expect each sleeper to match its own original commands
better than either other sleeper. These are different genomes and histories,
not a test of acquired identity alone. Save and restart between rooms.

At eight 60-round Yin checkpoints, compare still-floor pushes with the
effort write enabled and disabled. Expect a larger shortfall against the
wall than in free motion, nonzero writes and changed later commands.
A speed-only comparison should miss equal-speed motion in reverse.
Do not credit successful escape without actual movement away from the wall.

## Stronger check of individuality, specified after room one

A match between different readers may merely track genome differences.
Fork only Resonance from one overnight checkpoint. Let the same genome
experience a still floor and gusts for 180 ticks each (seeds 202601 and
202602), then put both through sleep. On the same new 180-packet test tape
from each unslept fork in sand (202603) require fewer command differences
against self than sibling even after excluding the first 40 ticks. This
tests retention of state shaped by experience, including short-term state.

## Is the sleeping memory connected?

After two rooms matched, test a competing explanation: the summary may
simply be ignored. On copies of the initial sleeping checkpoint, remove
only the summary from the reader. Keep pending writes, evolved tissue,
body and world. Expect changed commands in the still room if it matters.

## Initial results

The [sleep and wake instructions](../../pandora/DREAMSCAPE.md#sleep-and-wake)
use the two overnight populations. To reconstruct them, use the commands
in [the morning log](0847-dreamscape-morning.md) with Node 22.17. The source
folders here were Dreamscape-Growth and Dreamscape-Night in spawn/local.
Sleep is an opt-in simulation using a validated extension of the three
Mendel cards and the existing offline volume worker. The scheduler sets
the pause. All learning and action remain inside the creatures.

| Reader | Completed | Pending | Summary groups | Trace bytes before | After |
| --- | ---: | ---: | ---: | ---: | ---: |
| Resonance | 84586 | 13 | 159 | 3247832 | 39734 |
| Survival | 84587 | 12 | 814 | 3715679 | 200322 |
| Turtles | 84587 | 12 | 816 | 3717884 | 201288 |

Bytes measure the JSON trace object including pending writes. The brain
and body contain other state. Delays use per-tick counts and summed credit.
For strengths, retain sums of powers of the displacement from each log bin
centre, with and without credit, through order four. Apply the corresponding
Taylor coefficients of the reader at query time. This approximation is
specific to the existing reader. Neither scheme retains episode order.
The pending trace digest, total writes and save/load identity are checked
at each sleep. Two fresh processes reproduced the first wake exactly.

[Summary cut](../../pandora/dreamscape_sleep_cut.json). Deleting just the
summary changed 129, 160 and 103 of 180 live commands respectively in the
first room. RMS error increased in all three. This is a post hoc comparison
of different paths. The intact digest matches the original wake.

[Same-genome forks](../../pandora/dreamscape_siblings.json). Both sleeping
copies matched their own original on all 180 fixed packets. Substitution
changed 177 and 179 commands, including 137 and 139 of the last 140. This
is evidence of distinct recent histories surviving sleep. Body feedback
and short-term neural state also differ. It does not isolate a permanent
identity in the summary.

## Yin

[Effort results](../../pandora/dreamscape_effort.json). The only cut skips
the extra local familiarity write in volumes/effort.mjs. A scalar speed
shortfall gates that write along aligned tissue bends. We measured the
first 40 post-placement ticks, excluding the common incoming packet. The
mean normalized deficit was .886 at the corner and .119 in the centre.
The cut changed 1382 of 1440 live wall commands and 1382 on fixed-input
replay. At the wall, 1427 intact commands and all 1440 cut commands still
pointed into both walls. Every powered step travelled under 1 mm there.
No copy escaped. In the centre the comparable counts of changed commands
were 1352 live and 1342 replay.

On one synthetic packet per checkpoint, zero speed triggered the write.
Velocity aligned with the applied roll and the same velocity reversed
both gave zero deficit and dose in all eight. Other ports may distinguish
those velocities. The effort write senses lost speed and changes subsequent
choices, but does not measure directional progress. A useful next test is
whether any existing port distinguishes a blocked heading from a productive
one at the same scalar speed. No escape policy was added.

## Three live rooms · lead

[Room measurements](../../pandora/dreamscape_sleep.json). Each branch
continued its own body and brain across still air, sand and crosswind.
All 1620 quantized commands matched across the three pairs. In each of
nine comparisons root mean square forecast error differed by under
1e-12 and beat the uncorrected forecast on the same path. On each common
packet stream the matching sleeper differed on zero commands and the two
other sleepers differed on 177 to 180 out of 180. First-sleep total trace
storage fell 95.9%. Each final checkpoint accounted for 85139 writes.
A separate one-cycle resume from sleep-1 also succeeded.

The three rooms share one continuous history per genome. This does not
establish long-run equivalence, benefit over remaining awake or voluntary
sleep. The compact checkpoints remain local. Reproduce with the commands
linked above. Component tests use node --test volumes/test_dreamscape_sleep.mjs
and python -m unittest pandora.test_dreamscape pandora.test_aster_resonance
pandora.test_aster_survival pandora.test_aster_turtles.
