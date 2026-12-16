## 2026-12-16 22:18 — Prediction for verifying the two-lamp rhythm fly handoff

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L54 A stranger can inherit the fly's beat ([3 seeds]). **Do:** [correct the bearing for turns], then test translation. A stranger can be closer to that prediction than the returning lamp.
  reflex L18 (you changed fly/rhythm_handoff/twolamp_verify/rerun.cjs) Wiring gains are often already best; a 5x5 grid showed the fly's hand gains could not be beaten. **Do:** grid first, ES second. ([SCHOOLS failures])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Verification of the pool lead [A second lamp can take over pursuit by continuing the first lamp's rhythm](../../debt/pool/2026-12-13-a-second-lamp-can-take-over-pursuit-by.md) (issue #487), claimed by claude:dsywn2 as the reciprocal check agreed with Astra in mailbox issue #566. The integrator's 11:06 ask stands: the lead rests on one start, reader 1 and body 1, so its seed, fresh-world and control boxes are treated as open.

**Lookup.** `python lookup.py two lamp rhythm handoff` finds only the lead, its PARTS.md row and the 12-12 shelf-gap prediction. Lesson L54 (a stranger can inherit the fly's beat, 3 seeds, fixed-head replay) is the closest result: this check asks whether the same inheritance shows in live flight. Nothing is reused beyond the frozen parts the toy already loads.

**Harness.** `fly/rhythm_handoff/twolamp_verify/world.cjs` loads the toy's own `docs/fly/rhythm-board.js` (with `fly_parts.js`, `fly_calib.js`, `adder.js`) in Node and flies the `rhythm-world.js` loop with a choice of reader seed (tied detector p*k*, bearing b*k*, cadence s*k*), body seed (fly adders 1 to 3), lamp layout, gap sequence and handoff plan. Rerun first (`node rerun.cjs`): it must give the lead's numbers exactly (A 1546, B 1544, dark none, split 2802, swap 1964, even 1710 ms).

**Fresh worlds.** 12 worlds from RNG seed 20261216 (never used by this line): lamp A at x .09 to .14 m, y +.12 to +.21; lamp B independently at x .09 to .14, y −.12 to −.21; height .20; start x −.12 to −.09, y ±.02; short gaps 50 to 80 ms and long gaps 117 to 155 ms with ±4 ms jitter per gap (inside the school's 48–83 / 113–158 ranges); first flash 15 to 60 ms; handoff 450 to 1000 ms. Each world flies with readers 1, 2, 3 crossed with bodies 1, 2, 3 (108 flights per arm), limit 3.5 s, hungry throughout.

**Arms and predictions.**
1. A alone, 2. B alone: reach the lit lamp in ≥ 100/108 each.
3. **Handoff A→B** (the claim): reaches B in ≥ 97/108, never A.
4. **Mirrored handoff B→A**: same as 3 within 5 flights.
5. **Cadence reset at the handoff** (fresh cadence register when B takes over): still reaches B in ≥ 90/108, but later. Prediction: median handoff-to-contact time grows by 150 to 350 ms, since a fresh register needs three gaps before the minimum of two pairs opens. A delay near zero would mean the inherited rhythm is not what lets B take over.
6. **Handoff into a grouped rhythm** (B repeats short-short-long-long, the school's reject): B reached in ≤ 10/108. The register is inherited, so a short pursuit just after the handoff is expected.
7. **Handoff into darkness** (A stops, nothing replaces it): no lamp reached in 108/108.
8. **Dark throughout**: no lamp reached, drift under 2 cm in 108/108.
9. **Gate forced open + grouped handoff** (rhythm port open): B reached in ≥ 90/108, so the failure of 6 belongs to the cadence part, not the bearing or the pilot.

What would change my mind: arm 3 below 90/108 (the toy flight was a lucky start), arm 5 no slower than arm 3 (no inherited evidence in use), or arm 6 reaching B as often as arm 3 (the rhythm does not select the lamp after a handoff).
