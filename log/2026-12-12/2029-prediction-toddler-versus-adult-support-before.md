## 2026-12-12 20:29 — Prediction: toddler versus adult support before the first lift


Owner 12-12 20:26: "train a toddler body first and then grow it by design with live tuning". This is BACKLOG 2.1 (toddler vs adult support) and 2.2 (learn, then grow). Debt item `debt/research/2026-12-12-spatial-biped-balance.md` claimed.

**Growth body.** `biped/growth.py` rescales `human_spatial.xml` segment by segment, `SpatialBody(morphology='human', growth=g, stance=k)`. g=1 compiles to the identical adult (masses, body positions, damping checked equal). g=0 is a toddler: 0.856 m crown, 12.0 kg, head 18% of mass (adult 8%), hip 0.377 m (44% of height; adult 53%), hip spacing 0.117 m (31% of hip height; adult 20%). Factors grow geometrically between. Motor limits scale with stature³ (muscle), damping with M·L^1.5, armature with M·L² (dynamic similarity). Joint names, axes and ranges never change, so a controller on the adult's named ports runs on every stage. `fallen()` scales its pelvis-height line with the body.

**Body units.** Every controller gain in this experiment is written in body units: stiffness in W·L per rad (W weight, L neutral hip height), damping in W·L·T, T = √(L/g). This *is* the designed growth rule: a controller that is right for the toddler in body units is carried to a bigger body by recomputing W, L and T, with no learning. The research question is what proportion changes (big head, short legs, wide hips, relatively stronger muscles) break on top of that.

**Design.** Stages g = 0, 0.5, 1; stance factor 1.0 and 1.4; 8 velocity-perturbation seeds × 2 mirrored sides = 16 starts per cell (perturbations in body units). Two stand-ins, both handwritten scaffolds behind the joint-target port:
1. *Neutral servo* (the 12-11 baseline, its adult gains 220/16 and 65/6 converted to body units): stand 10 body-seconds... reported as 30 T (9.2 s adult, 5.9 s toddler).
2. *Stiff stance* (leg stiffness 1.5 W·L/rad, above the W·h_com needed to hold an inverted pendulum) with a scripted lateral weight shift: legs tilt so the pelvis moves a full half hip spacing over the support foot, hold, a forced lift of the other foot (hip .3, knee −.6, ankle .3 rad), lower, shift back, stand. Scored: peak support load and minimum swing load (body weights, solver normals as in the 06:27 fixture), clearance ≥ 1% of hip height, falls, both feet down and up at the end.

**Predictions.**
- Neutral servo: neither stage stands the full horizon in most starts (ankle stiffness 0.69 W·L total is below W·h_com: 1.06 adult, 1.22 toddler); toddler falls sooner in body time because its centre of mass is higher relative to leg length.
- Stiff stance: swing sole reaches < 0.20 BW in ≥ 12/16 starts at every stage (the 06:27 failure came from a 12 N m roll moment that never moved the pelvis over the foot, not from the body). Toddler unloads at least as often as adult; its relatively wider stance makes the shift larger but its relative strength (1.38× adult in W·L) gives margin.
- Forced lift clears in most starts where unloading succeeded; recovery fails more often for the adult.
- Stance 1.4 helps neither stage's unloading (the shift scales with it) but makes standing more robust laterally.

What would change my mind: if the toddler fails where the adult succeeds in body units, toddler-first is not an easier school for this body and growth should start elsewhere (e.g. a stronger or squatter body).
