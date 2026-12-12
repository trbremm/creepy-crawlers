## 2026-12-12 22:23 — Reference bug retrofit: design and predictions


Thread "Retrofit the critters bug as reference" (claude:h2egye, Integrator role). Owner 21:19 UTC: "Yes" to retrofitting ONE bug first, the critters
library bug, as the project's reference creature, with only parts that have earned it, the old version switchable, other creatures after it wins or ties.

**Split with the density Director** (thread "Direct the pending density fixes", asked 22:21): they keep the part-level field swaps and their module tests
(relay, angle, clock/wave, leg, seek). This thread does the whole-bug acceptance test, the scan antennae's field hold/override, the compiled board
and the recipe for the other creatures.

**Reference bug** = the toy's library bug as it runs by default: bugs A, B, C (`library/export_libbug.py` BUGS: clock + wave = wave_invert_s2/s3,
cord = relay_s1-3 summed, twist = angle_s2/s3, legs = leg_s2/s3), eye ring (bearing_s3 + steer_s1) + danger eye, bend turning.

**Candidates** (shelf density verdicts today): angle_field_s2/s3 (ready, hold ½x-3x); wave_invert_field_s1-3 (ready, hold); frelay_L1H3_s1/s3 (hold, but
NOT ready: s2 fails its bar); hold_d97_field_s1-3 and override_field_s1-3 (ready, hold) for the opt-in scan antennae. No swap: leg (no field leg passed,
0/4 seeds), seek/eye ring (no field version that wins), bend follow chain (already averaged, holds).

**Test, two levels**
1. Whole bug in Python (`library/compose.py` Brain with every `port.Strip` routed to `fieldpart.CloudStrip` at density m, fresh cloud per draw):
   m = 0.5, 1, 2, 3; bugs A, B, C; 3 cloud draws; 10 fresh worlds; arms: current, one arm per swap, retrofit (all swaps that do not lose).
   Measures: food eaten in 60 s, share of 5 s windows stuck. The eye ring (old Ribbon kernel) stays 1x: said with the result.
2. The toy itself at 1x (`walk/web/danger_toy_eval.js` pattern, page with a switch between current and reference parts): fresh island seeds not used
   before, same worlds for both arms: food, deaths by pit, spider, starving.

**Acceptance** (set before the runs): retrofit wins or ties at 1x-3x (food within the 95% interval of the paired difference, or better) and improves ½x.

**Predictions**
- angle_field: ties at 1x, better at 2x-3x (the summed angle part fails off 1x).
- wave_invert_field as clock+wave: loses at 1x (Director: field wave costs a third of the food at exact 1x), better at 2x-3x. Expect it to be left out.
- Whole retrofit at ½x: improves on the current bug but stays far below 1x (under half the food), because the legs (summed 16-point leg_s2/s3,
  no field version) fail off 1x. If ½x reaches 1x food with the old legs, the leg is not the bottleneck I think it is, and that would change the
  next school (the Director's leg school).
- Compiled board: the compiler today takes single cells (angle, hold, override, adders, gear) but not multi-slice chain pieces (wave, cord), the
  closed clock ring, or the eye ring's Ribbon kernel, and the board gate refuses leg_s3 (summed links). Expect "about 1 of 7 modules compiles"
  (the twist joins), and the rest to be asks for the compiler.
