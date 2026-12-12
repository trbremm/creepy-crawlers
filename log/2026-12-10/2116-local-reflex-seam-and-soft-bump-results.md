## 2026-12-10 21:16 — Local reflex seam and soft bump results

Protocols: [local reflex and half-turn](2112-pre-run-local-reflex-signals-through-a-half.md), then [soft dodge on bumps](2115-pre-run-soft-dodge-from-a-local-touch-seam.md). Used Cloud CPU, FEEL=ray, the three frozen ray leg controllers and the stock six-legged body. The earlier crawler has obstacle-sensitive local actuation. The obstacle pushes its body out, but its feet can cross the obstacle. The nominal angles and the paired phase offsets/body seeds are interventions, not a fully crossed angle-at-contact and gait-phase measurement.

**Passive reflex recordings.** 72 worlds, 200 ticks each. Contact occurred in 57/60 obstacle worlds at nominal −55/−30/0/+30/+55 degrees (11/12, 12/12, 12/12, 12/12, 10/12) and 0/12 clear. Head-on contact occupied 1544 ticks out of 2400, compared with 154 and 184 at the two steep off-axis settings. In the head-on condition the effect of zeroing this leg's ray on instantaneous swing command averaged 0.0157 while gripping and 0.0920 otherwise. Its immediate effect on oscillator phase increment reached 0.2007 rad. The reflex path affects both movement and rhythm, and the unsplit grip average would hide that difference.

| Density | Equal-input seam check | Half join reduced mean signal over aligned intervals | Rotation bar, plain | Rotation bar, half | Apparent extra late trace, eligible runs |
|---|---:|---:|---:|---:|---:|
| ½× | 72/72 | 72/72 | 0/72 | 41/72 | 72/72 |
| 1× | 72/72 | 71/72 | 0/72 | 55/72 | 6/6 |
| 2× | 72/72 | 70/72 | 0/72 | 51/72 | 6/6 |
| 3× | 72/72 | 70/72 | 0/72 | 55/72 | 5/5 |

The equal-input check verifies the seam arithmetic at a (fixed) join. The observed-field half-return can carry signal into silence, but an extra all-silent control showed that closing the shelf relay itself creates an offset: its last ten ticks were 0.380 RMS above open at ½× and 0.017–0.034 at 1×–3×. The table compares against an open silent reference, so it does not isolate stimulus memory, especially at ½×. Quarter-turn traces were scored in the run; raw JSON keeps unrotated traces and the rotation comparison scores. The failed rotation bar motivated the exact join in the next probe.

**Soft bumps.** 60 matched starts across three controllers and three arms (180 runs). All 48 obstacle starts touched with identical histories through the first bump and had the full score window. All 12 open starts had exactly zero bias in all arms. The half seam pointed away on 2258/2258 eligible bias ticks and the plain join on 0/2420. Over the first 0.6 s after a bump, half added at least 0.02 rad of away-signed yaw relative to baseline in 26/48 starts. Plain reduced away-signed yaw by that amount in 18/48. Both orderings held in 13/48. Neither arm reached the pre-logged two-thirds bar. Median away-yaw changes versus baseline were +0.0257 rad for half and −0.0011 for plain. Median away-displacement changes were +0.0235 and −0.0066 m. The half-turn reliably reverses the *steering contribution*; the body and its active foot strokes determine the realized turn.

**Verification.** Recreated three reflex recordings exactly and checked their stock rollout trajectories within 1.1e−14. Recreated nine soft-dodge runs exactly and checked every first-contact history. Raw [reflex seam](../../walk/results/reflex_seam_20261210T201353167037Z.json) and [soft dodge](../../walk/results/soft_dodge_20261210T201523577046Z.json). The direct seam works as an operation. The relay transfer and the actuator timing remain open. No dead-end experiment was run.
