## 2026-12-12 — With an ideal cue, BOLT can withdraw after a need-gated urge

The [pre-run body feasibility gate](1112-prediction-for-ideal-bolt-cue-body-recovery.md) passed in five of six fixture combinations in both orientations. A single equal-motor reverse pulse lifted the imposed contact in all 12 active runs and drove the body outward at 50 mm/s or faster for three consecutive 20 ms samples. Ten active runs also crossed 20 mm of clearance in the scoring window. None of the 48 controls sent a pulse. Each matched constrained control stayed against the plane with zero outward clearance.

| Floor | Approach power | Max clearance (mm) | Time to 20 mm (ms) | Three outward samples at 50 mm/s (ms) | Ideal cue and urge cleared (ms) |
|---|---:|---:|---:|---:|---:|
| Nominal | 130 | 162 | 380 | 280 | 160 |
| Nominal | 155 | 158 | 380 | 280 | 160 |
| Nominal | 180 | 154 | 380 | 280 | 160 |
| Slick | 130 | 29 | 720 | 580 | 260 |
| Slick | 155 | 27 | 740 | 600 | 300 |
| Slick | 180 | 19 | Censored by episode end | 620 | 300 |

Each timing starts at the first qualifying cue. The final slick condition reached the cue at tick 53, so the 90-tick episode left 37 ticks or 740 ms instead of all 800 ms for the clearance score. It counts as a failure under the declared fixed episode cap. The run leaves open whether the body would have gained the remaining millimetre in the final 60 ms. The nominal cases had more traction reserve, and the two fully observed slick successes reached the clearance threshold near the deadline. The clearance bar is therefore sensitive to both the body and the observation horizon.

Identical constrained states, command queues and applied drives were checked before the fork. The neutral control ran the same high-need reaction and received the same strong cue, while an intervention at its actuator inlet held the consumed urge at zero. The low-need control still received the ideal shortfall cue. The masked and free controls had high need with weak cue. The active arm received 24 reverse motor ticks after the 80 ms delivery lag and then coasted. Its movement changed the next contact observation. During continued clipping in the neutral arm, the reaction could remain high. Straight, one mirrored, and two mirrored configurations gave the expected world-axis sign reversals and invariant cues, local motor powers and clearance.

This is live simulator evidence with a feedback loop through the ideal contact-derived evidence port. It establishes a limited act the body can express when a need recruits an urge. The plane applies only a unilateral constraint to the stock body translation while the shell and motors remain live, and the arena boundary never fires. The action scaffold provides a single withdrawal, with no learned choice, return to roaming or retained habit. The prediction names the replacements for the ideal cue, supplied need, handwritten reaction and single pulse. The next movement comparison, once sensing supports the cue, should ask whether the same urge and a body-native action can restore subsequent exploration after contact clears. A comparable test of cue timing should budget recovery time from cue onset so a late approach cannot shorten the observation window.

Run `node sphero/check-bolt-ideal-cue-body.mjs` from the repository root. Add an unused gzip output path to retain the sample trace. [Recorded trials](../../sphero/results/bolt-ideal-cue-body-2026-12-12.json.gz).
