## 2026-12-17 21:10 - Online growth and shrinkage

#233. "I still want to turn this into a grow/shrink mechanism for brains to adapt on the fly". Prediction before testing. Interpret as reallocation of live tissue within one lifetime. #230 (aa45d5ea) reached the slot cap and lost early preferences. #225 warns that passive coupling can mimic persistent use. Lookup shrink and pruning found no shelf job. Chorus changes whole points by episode, Growing has reciprocal edge pairs and ancestry. Reuse its native clipped bend overflow, local fast energy and cold motor assay, keeping the irreversible host as control. The latch pruning log warns quiet alone cannot establish irrelevance.

Intervenability suggests a reversible material experiment. Start at .0004 mean fast energy per pair (one tenth the wave signal regularizer), 96 consecutive quiet ticks. Expect fewer active pairs in a gap than under continued drive and renewed growth on the other port. If both lose all buds or the gap continually recruits, local energy may be a poor use measure. Test direct switches too. Measure pull, never use it to vote on retraction. A change in count alone cannot show adaptive value.

### Reversible tissue in one lifetime

The [optional material](../../volumes/reversible_buds.py) extends Growing. No change to the original host's default dynamics. A bud is a node and two reciprocal springs. A quiet leaf returns its slot after 96 consecutive ticks below .0004 mean fast energy. A dependent branch keeps its parent. Packing remaps endpoints and parent edges while preserving surviving wave, bend and pressure state. Never remove the original 107 edges. No clocked phase or external size request enters the material. The numerical criteria are supplied scaffolding. They measure recent activity, not usefulness.

First [pilot](../../pandora/results/growth/turnover.json) invalid for inference. The older cold reader used shallow copies and incremented live quiet counters during challenges. Reproduce the fault only on a scratch copy by substituting readout(h, True) for probe(h) under --retract-only. The corrected probe isolates the counter, disables retraction and makes no writes. A regression test compares every tensor before and after.

[Retraction alone](../../pandora/results/growth/turnover-clean.json) still left 744/768 slots occupied after silence. The existing slow trace outlasts motion and negative bend overflow can still recruit. Lookup overflow gave no directly applicable replacement. [Clearing quiet edges' growth pressure](../../pandora/results/growth/turnover-gated.json) freed all slots but only 3/12 hosts regrew, adding six buds total. The [default](../../pandora/results/growth/turnover-protected.json) also pauses local bend and strand loading if fast energy is below floor or less than half slow energy. Sensing and waves continue. This changes plasticity during stimulation too. The full improvement cannot be attributed to pruning alone.

### Active buds summed over four founders and three material seeds

|Middle and final drive|336 after A|672|1008|
|---|---:|---:|---:|
|Silence then B|241|0|473|
|[5% A then B](../../pandora/results/growth/turnover-weak.json)|241|144|603|
|Continue A|241|250|250|
|Switch straight to B and continue|241|368|369|
|[Delay retirement beyond run](../../pandora/results/growth/turnover-delay.json), silence then B|241|241|726|

All 12 grew, shrank and regrew in both reduced-drive tests. At 5% all retained some buds. Founder 0 seed 4050 went 20 to 13 to 55. No denied births under the default in these schedules. Delaying retirement alone caused 14 denied attempts in the gap arm after return. [Tenfold floor](../../pandora/results/growth/turnover-higher.json) also cycled in 12/12 and retired only two buds at the direct switch. Continued full drive mostly retained tissue. Fixed capacity remains 64 pairs per host. The arrays reuse slots, no allocator memory saving claimed.

Cold native pull on new isolated inputs uses #230's contrast and criterion. After silence then B all 12 favored A both with and without retirement. Mean normalized A minus B contrast was .1305 versus .2507 when retirement was delayed. Anatomy and response changed. No preference target, demonstrated functional advantage, or protection of rare memories. One next test is to challenge a rarely used distinction before and after shedding, comparing an equal number of randomly removed leaves. The isolated volume runs with hive disconnected on supplied waves and dose. No live animal or hardware was controlled.

### Try it

Run python -m pandora.reversible_buds --seeds 4050 --gap-gain .05 and vary --patience or --floor. Rows show tick, active, cumulative retired and blocked births for gap, steady and switch respectively. Each phase lasts 336 ticks. The same volume runs throughout, with local genome writes enabled. Use Reversible in place of Growing with the same validated Unary founder and call wave, breathe and learn as in [the runner](../../pandora/reversible_buds.py). Dose is .1 here. For CPU restart use bud_life.snapshot and resume on a fresh matching host with identical settings. Slot indices can move after retirement. Use birth tick within a host to track identity.

Replay with python -m pandora.reversible_buds --json plus the options below. Compare runs, ignoring metadata added after pilots. Sources are births seed 2124 rows 0 to 3, materials 4050 to 4052, inputs 8101. Each row orders three paths per founder. Run python -m pandora.turnover_report to summarize the committed files.

- Clean uses --retract-only.
- Gated uses --live-only --allow-fading.
- Protected uses --live-only.
- Weak, higher and delay each use --live-only with --gap-gain .05, --floor .004 and --patience 2000 respectively.
- python -m unittest pandora.test_reversible_buds pandora.test_somatic_buds passed 12 tests including restart, unchanged observer state, compacted branches, full slot reuse and actual growth cycle.
