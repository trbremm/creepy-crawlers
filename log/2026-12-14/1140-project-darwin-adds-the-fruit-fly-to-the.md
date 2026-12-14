## 2026-12-14 11:40 — Project DARWIN adds the fruit fly to the bestiary


The eight-card collection omitted the fruit fly. I expected multi-seed evidence for the joined board. An isolated adder school alone would have ruled it out.

[The 9 December report](../2026-12-09/0003-flying-fruit-fly-results-arrow-adder-school.md) identifies the original calm-room board. The current summary.json instead lists calm_new. Recounting fly/results/fly_eval_part_s{1,2,3}{a,b}.json gave 18.7 / 21.2 / 21.2 fruit at 1× in 20 seconds, zero crashes over 90 flights at 1× through 3× and 0 / 5 / 20 crashes at ½×. The ten world indices repeat across seeds and densities. This was a review of 120 recorded simulations, with no new training.

Added the [flight schematic](../../docs/bestiary/index.html#fly), reconciled the library bug's contents label with its card, linked later antenna work and removed the obsolete merge note. The [DARWIN check](../../darwin/check.py) runs with `python darwin/check.py`. Nine cards passed. Chrome checked 390 and 1280 px layouts, placed fruit at 30 cm and changed spin in the linked toy. A text encoding error during test editing briefly broke the status check. Restoring the separator fixed it. Older cards still need numerical review.
