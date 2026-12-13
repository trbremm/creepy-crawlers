## 2026-12-13 15:00 — Settling in the whole bug: design and predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L27 A whole creature can starve on any jittered cloud, even at 1x, while each part passes alone. **Do:** test the creature on jittered clouds at ½x-3x, not only the exact 1x sample. ([reference bug])
  lesson L58 Below 1x, fineness (state beyond ring harmonics 0-3) predicts which parts lose better than linearity. A sparse sample settling its own links offline to match its 1x self rescues 10 of 12 losing pa
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 14:57: "Do the settling". Read as: build settling into how parts run (opt-in, so nothing on the shelf changes by surprise) and test it where it matters, in a whole creature. Lookup: L57-L59 (this thread), L117 (growing thread: settling toward the past self keeps 84-99% of a skill; gate it), L27 (a whole bug starves on any jittered cloud, even at 1x).

**Code.** `library/settle.py`: `Recorder` logs every strip's inputs during a remembered day; `settle(st, ref, X, mode)` fits read-out, per-point or per-link gains so the resampled strip's slice arrows follow its own 1x self (same slots, jitter-free 1x cloud) on those inputs; task-free, no teacher. `bug_density.py SETTLE=readout|point|link`: the exact-1x bug lives one day on world 900000 (never tested) while every strip's inputs are recorded; then on every test world each resampled strip of MODS settles on its own recorded inputs before the day starts.

**Test.** Critters toy bugs A and C (toy specs, legs leg_field_half2_s3, legs-turn), ALL modules resampled (clock, wave, seek, cord, legs, twist) at ½x, 1x (jittered) and 2x, worlds 500000+, 10 each; arms none / readout / point / link.

**Predictions.** Unsettled whole bug is poor everywhere (L27); settling lifts ½x and jittered 1x to at least 70% of the exact-1x bug (13.3 / 11.9 before the leg swap; half2 legs 11.6 / 11.0 with only legs resampled); point >= readout (the clock ring and wave chain need their links settled, L58); 2x needs little. Would change my mind: settling helps legs alone but not the whole bug (then the modules' errors interact, and each module's 1x self is not the right target inside a body).

## Results (bugs A / C, food per day, worlds 500000-500009; every module resampled; legs leg_field_half2_s3)

Exact 1x bug (no module resampled): **11.6 / 12.4**.

| density | none | read-out | per point | per link |
|---|---|---|---|---|
| ½x | 0.1 / 1.7 | 1.8 / 2.6 | 5.0 / 5.5 | **9.0 / 9.3** |
| 1x, jittered | 0.6 / 3.3 | 8.3 / 8.6 | 6.9 / 10.4 | **11.3 / 10.7** |
| 2x | 0.0 / 0.0 | | 8.4 / 8.9 | **8.6 / 9.7** |
| 3x | 0.0 / 0.0 | | | **9.0 / 10.8** |

Raw: `library/results/bug_density/toy_leg_field_half2_s3_settle-*_{A,C}_ns4_m*_clock-wave-seek-cord-legs-twist_sw-legs_w5.json`. Settling costs ~25-40 s per world (all strips, 150 steps each, one core).

**Against the predictions.** Unsettled whole bug starves at every density, 1x jittered included (L27 confirmed). With every part settled per link toward its own 1x self on one remembered day, the bug eats 76-81% of the exact bug at ½x, 2x and 3x and 91-97% at jittered 1x: the prediction (>= 70%) held. Wrong: "point >= read-out" holds at ½x but at jittered 1x read-out beats point on A (8.3 vs 6.9); and per point is not enough in the whole bug (5.0 / 5.5 at ½x), unlike the legs alone (9.6 / 10.2): with every module resampled, the chains and the ring need their links settled (L58). Odd: settled bugs travel much farther than the exact bug (dist 22-52 vs 13-14) for less food; they walk more and turn less well. Not yet explained.

**What it says.** A creature made of field parts does not need its parts re-schooled to live at another density, or on a jittered cloud; it needs one night of settling after a remembered day, each part pulling its sample back toward the self it was schooled as. The parts keep their learned rule; the sample learns to read and link like the field. Rests on one creature build (toy specs, half2 legs), two bugs, 10 worlds per cell, one remembered day (world 900000).

**Next.** Settle target = past self instead of exact 1x (growing thread, L117); a gate for parts that should not settle; why settled bugs over-walk; other creatures (fly, fish).
