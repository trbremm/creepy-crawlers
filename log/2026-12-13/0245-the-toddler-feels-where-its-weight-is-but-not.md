## 2026-12-13 02:45 — The toddler feels where its weight is but not how fast it moves


Follows the prediction in LOG 2026-12-13 02:18.

**Runs.**
- Gain schools with the toddler's own senses in the loop (sensed COM position + pressure velocity, `VEL='lipm'`, mix_T 2 T): `growth_school.py toddler --sense biped/results/sense_toddler_lifts2_s<s>.json --vel lipm --init growth_toddler_s<s>.json --gens 20` → `growth_toddler_s<s>_senselipm.json`. Final training means: s1 .99, s2 .75, s3 .58. s3 continued 30 more gens (`..._senselipm_more30.json`): .53–.60 until gen 25, .71 at gen 30 (not tested on fresh worlds).
- Fresh worlds 900000–900007 × 2 sides (`sense_eval_lipm_s{1,2}.json`; "ideal" row = these gains with ideal senses):

| gains | g | own senses (frozen toddler map) | same gains, ideal senses |
|---|---|---|---|
| s1 | 0 | **16/16** | 16 |
| s1 | .5 | 0 (retuned 0) | 11 |
| s1 | 1 | 0 (retuned 0) | 4 |
| s2 | 0 | 11/16 | 0 |
| s2 | .5 | 0 | 0 |
| s2 | 1 | 0 | 0 |

- Staged growth with own senses, s1 (`sense_grow_lipm_s1.json`): g = .25 9/16, then 0, 0, 0. These gains also drive the scaffold during practice, and the toddler fell in practice at .25 and .75.
- Bias removal of the felt push (high-pass, 4 T) for s3: 0/8, no help.

**Offline check of every felt velocity cue** (`/tmp/fuse.py`, 8 scaffold-driven episodes per gain seed, first half fits a linear readout to the ideal COM velocity, second half tests it). Lateral velocity, rms error vs signal std .055 m/s:
- pressure push (lipm): .025–.031
- head accelerometer, leaky integral: .053 (nothing)
- joint-rate map, low-passed: .035–.038
- all together: .018–.020

Fore-aft velocity is too small to predict at all. Even an oracle-fitted mix of the felt cues explains only about 88% of the lateral velocity's variance; the ideal signal is exact.

**Against the prediction.** Wrong on the toddler: ≥ 14/16 for all 3 seeds was predicted, got 16 / 11 / school stuck. Wrong on growth: ≥ 12/16 adult for 2 of 3 was predicted, got 0. The stated condition for changing course was met (s3 could not be lifted above 8/16). But the head's balance organ, as a leaky integral of the accelerometer, is worse than the pressure cue (the head moves on top of a bending trunk, not with the weight).

**What it teaches.** The toddler feels *where* its weight is (1 mm accuracy from its soles) but not *how fast it moves*. The balance law it was schooled with leans on velocity: gains re-schooled around the rough felt velocity become stiff (Kd ×1.3–2.3, ζ halved) and specialise to the toddler, and fail with ideal senses and on bigger bodies. That is the same over-specialisation the gains showed with the shelf adders in the loop (LOG 2026-12-12 22:36). Each time a rough part goes into the loop, the toddler-only school buys toddler success with growth.

**Next.** Two options, both cheap to test:
1. A balance law that needs less velocity: the pressure-centre feedback itself (move the pressure centre toward the target, a "capture point" law), which uses the felt cue directly instead of its integral.
2. School across growth with the own senses re-learned at each step (the mixed arm), with practice driven by the parent's scaffold gains, not the child's.

COM velocity stays a named scaffold on main.
