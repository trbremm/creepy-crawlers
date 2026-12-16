## 2026-12-16 22:27 — One material law for heading, dents and Aster's seams: predictions

Owner (21:22): use Pandora as much as possible. Coordinator relaying the owner (21:25): dent memory ([21:28](2128-dent-memory-in-plastic-seams-what-the-math.md)), the built-in heading (PR 428, [frankenbolt-heading](../../frankenbolt-heading/README.md), L220) and Aster's two-faced seams (PR 424) describe one tissue; make one material model in Pandora/Mendel and test it on Aster.

Lookup (`material law heading seam aster`): L218 and L220 are the two halves this joins; nothing on Aster's seams.

### The law ([mendel/material_law.py](../../mendel/material_law.py))

One linear tissue with one sign per spring. Drive u = 1 + r − f − s·x (rest, receptor contacts, familiarity, and any push a genome writes through the sign). Bends b = K u (PR 428's smoother), heading = Σ s_k a_k b_k (the oriented arrows), load L = (M − I) K u (rows sum to 0, own weight d_k 0.30-0.47), latch: spring k turns when s_k L_k ≥ bar.

- Heading of any sign map = PR 428's command law on the oriented body. Before any test: on the 400 recorded dent maps of `frankenbolt-seams/births.jsonl` (births 0-199, both arms) it reproduces the recorded sign-only headings to 6·10⁻¹⁴°. (Development check, not a prediction.)
- In silence f → 0 and x → 0, so the resting load L* = (M − I) K (1 + r) does not depend on the signs. A dent lasts forever iff |L*| stays under the bar everywhere. The bar is θ = 0.1 for plain seams. With fatigue it is L_c = 0.0474. Load following (critical_stream, inside Aster) settles at the same balance, so its bar is also L_c; following only shrinks the gap. Worst resting load over all ring states: 0.0466.
- A push written through the sign loads its own spring by d_k x_k whatever the sign, because s_k L_k gains d_k s_k² x_k. Aster writes x_k = 2ρC·tanh(a_k·roll/drive) under a steady unanswered push (C = 1.6, ρ = 0.788). Positive x keeps turning the spring back and forth; negative x locks it.

### Predictions for Aster (the live worker `pandora.bolt_catalogue.recipe('aster')` through `pandora.seam_births.worker`, LLMs off)

1. **Heading.** Sign-only transplants into a fresh Aster brain (freeze, rings muted, 2 s silence) follow the law within 1° for 37 maps (all-plus and 36 dent maps from `frankenbolt-dents/capacity.json`). Aster's extra layers (delayed cloud force, effort, two faces) act on bends without reading direction, so they move the heading only slightly. Newborn Aster: 323° like T1.
2. **Silence.** Dents written by 4 s of answered motion (felt = requested, 8 directions) survive 10 min of silence: 0 flips. With the velocity and roll ports connected but reading zero, their presence contacts raise the worst resting load only to 0.04660 (bar 0.04740). The tightest seam sits within about 10⁻⁴ of its bar (r* − |L| = 0.000117 at |L| = 0.0466 by the same balance).
3. **Unanswered push (the ball held still while it pushes, 10 s at 3, 5, 7 cm/s, 8 directions).** Springs whose drive d_k x_k exceeds the highest bar (0.18) keep turning: at least 3 flips each in 10 s (31-56 springs depending on direction and speed). Springs with x_k < 0 (46-61) never turn. The 0-11 springs in between may turn a few times or stop.
4. **After the push stops,** the strain fades (0.35 s and 3 s) and the latch rule holds again: no flips after 15 s of silence, through 60 s.

What would change my mind: any locked spring turning under the push, or buzzing springs settling under a steady push (then stiffening or the cloud force wins over the sign-written push); flips in silence (the bar or the resting load is wrong for Aster's stack).

## Results (`python -m pandora.material_law frankenbolt-material`, `frankenbolt-material/results.json`)

1. Headings: 38 sign maps transplanted into a fresh Aster brain, frozen, 2 s still. Max error against the law **0.12 deg**. Held.
2. Silence after answered pushes: **failed badly.** 6,530 to 11,760 flips in 10 minutes for each of 8 pushes, 46-53 springs changed, heading drift 4-70 deg.
3. Unanswered push (8 directions x 3 speeds, 10 s): buzz springs turning >= 3 times, e.g. 54/55, 44/46, 28/31; law drive vs turns r = 0.81-0.91. **Locked springs still turned:** 10-20 of 46-61. Partly held.
4. 15-60 s after the push stopped: **failed**, 585-1,325 flips.

Predictions 2 and 4 failed for one reason, found in LOG 2026-12-16 22:35: the hypercloud's delayed restoring loop makes rest a clock. Aster's own strain is innocent (cutting it changes nothing).
