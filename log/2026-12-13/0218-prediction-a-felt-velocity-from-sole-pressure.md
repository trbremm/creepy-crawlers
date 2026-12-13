## 2026-12-13 02:18 — Prediction: a felt velocity from sole pressure, and gains re-schooled with the toddler's own senses


Follows LOG 2026-12-13 01:26 (sensed COM position works; sensed velocity from the joints fails). Person asleep 02:16; coordinator: keep this line going overnight.

**Velocity from pressure (built, `VEL='lipm'` in `biped/growth_sense.py`).** The weight runs away from where the feet press: ẍ = g/h (COM − pressure centre). COM − pressure centre = Σ over soles of load share × (sensed weight offset over that sole − that sole's own pressure centre), so it needs only the body sense and each sole's own pressure map (no inter-foot geometry). Integrated, and pulled toward the smoothed change of the sensed position with time constant mix_T. Unlike the joint-rate velocity, a rolling foot does not feed straight back: the acceleration goes through an integrator.

**Quick look (selection worlds 800000–800003, both sides, toddler).** Gains s1 with toddler map s1: mix_T 2 T → 8/8, 4 T → 7/8, 8 T → 6/8, 0.5–1 T → 0/8. Gains s2 and s3: 0/8 at every setting (s3 falls at 6–10 T). Velocity error offline .02–.05 m/s against a .05–.1 m/s signal, worst after landing (sensed-position bias 4–8 mm). The pendulum relation leaves out the trunk's and head's own spin, so this is its expected limit.

**Plan.** Choose mix_T = 2 T (selection worlds, s1). Then re-school the nine gains with the toddler's own senses in the loop (sensed position + pressure velocity; `growth_school.py toddler --sense biped/results/sense_toddler_lifts2_s<s>.json --vel lipm --init growth_toddler_s<s>.json --gens 20`), seeds 1–3, and test on fresh worlds 900000–900007 × 2 sides at g = 0, then through staged growth.

**Prediction.** Re-schooled gains reach ≥ 14/16 on the toddler for all 3 seeds (the gains learn to trust the felt velocity less). Growth carry with the sense re-learned in steps: ≥ 12/16 at the adult for 2 of 3 seeds. **Would change my mind:** if the school cannot lift s3 above 8/16, the pressure velocity is too poor and the balance organ in the head is needed after all.
