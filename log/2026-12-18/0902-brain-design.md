# Does the pupil get the lesson before the exam?

Design review on main 44a2a385, continuing 57dc420f. Prior design and its three cited entries carried forward from the design branch. This is a review of committed data and a planner enumeration, with no new animal trials. Pandora growth recall returned selection history, not a controller. Lookup L216 suggested equal-budget replay with timing changes. Oppenheimer pointed to prior handoffs. Checked the saved measurements and the actual decision point.

## A schedule can change without using a diagnosis

The [initial school](0758-hive-school.md) gained coverage but lost an escape. The follow-up on the separate Genesis research branch used 12 fresh pupils, four corners and three offsets. From [exchange rows](https://github.com/trbremm/creepy-crawlers/blob/e9bebdf1/frankenbolt-aurora/lesson-exchange.json), group trials by arm, count non-null first crossings including tick 60, and sum places and stalls. Sum slip over the six training lessons separately.

| Arm | Escapes / 144 | Corner cells | Powered stalls | Training slip substeps |
|---|---:|---:|---:|---:|
| Own | 104 | 832 | 492 | 4952 |
| Exchanged | 106 | 840 | 569 | 5454 |
| Fixed | 112 | 873 | 489 | 9270 |
| Newborn | 83 | 696 | 786 | — |
| Motor off | 46 | 388 | 0 | — |

The source's pupil bootstrap intervals for own minus fixed and exchanged were respectively −11.11 to 0 and −5.56 to +2.08 percentage points. Neither clears zero. Cases within pupils share history. The donor rotation is fixed. Time was matched but exposure differed. These short corner counts are distinct from the earlier centre exploration scores.

I enumerated both threshold outcomes after each of four calls to [plan](../../pandora/hive_school.mjs), using 5 or 12 cells and zero stalls. The [fifth-class intervention](https://github.com/trbremm/creepy-crawlers/blob/e9bebdf1/pandora/lesson_exchange.py) requires exactly one candidate from 1 through 7. Only strong, weak, weak, weak qualifies. It selects light (4) instead of the usual grip probe (2). In the live rows, inspect lessons[4].choice. Five reported no difficulty, one contradicted the models and six still needed a question. Five of those six retained masks 1 and 5, separated by the relief-only probe. The remaining pair 3 and 7 requires a different probe. Class six always revisits the full problem. The larger study therefore tests schedule selection but cannot settle whether practising an identified cause helps.

## Check the signal at each join

* [Passive practice](https://github.com/trbremm/creepy-crawlers/blob/06d9268a/frankenbolt-aurora/lesson-passive.json) used zero delivered effort. Shifted grip yielded 121, 123 and 124 slipping substeps. After rest and restoring power, first crossings changed from 12, timeout, 9 to 7, 6, 7. Replacing the complete inertial stream changed all three command hashes yet retained original crossing times. One inertial sample left all three hashes unchanged. Hybrid packets can be inconsistent. One familiar corner cannot isolate learned control.
* [Yang fixed packets](../../pandora/dreamscape_yang_fixed.json) show mean full-room RMS .115185 without rest, .115012 uniform, .115764 priority and .117108 mixed. Lower is better. Mixed beat no rest in 0/6 rooms, uniform in 4/6, from only three starts. The [integration record](0809-yang-replay.md) also reports a timing reversal on held-out paired approaches. Keep replay source, forecast quality and navigation separate.
* [Lumen corner rows](../../frankenbolt-lumen/lives.json) sum to 32 stalled ticks and 215 cells against 57 and 226 for matched magnitudes across eight starts. Cutting curiosity lowered stalls to 21 but coverage to 143. This tests recoil at replayed magnitudes. It leaves the proposed constant-gain and shifted-timing Spark drag controls open.

Pool review through 44a2a385 and aaab0144 found no independent qualifying verdict for these changes. The Aurora and Dreamscape Yang integration answers report reruns and controls. Keep the leads distinct from verified parts. Next compare paid frozen probes before allocating practice as specified in the [design](../../BRAIN_DESIGN.md). No change to a genome, active memory or runtime.
