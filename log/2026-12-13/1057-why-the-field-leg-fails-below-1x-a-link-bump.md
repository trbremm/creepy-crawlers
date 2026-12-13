## 2026-12-13 10:57 — Why the field leg fails below 1x: a link bump narrower than the gap between points

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L26 The field leg's ½x loss sits inside the leg's own slices, not its connections, and starts anywhere below 1x (¾x = ½x). **Do:** fix the part's interior, not the port. ([density curve], [debt item])
  reflex L22 (you changed library/legwhy.py) DAgger rounds never helped the leg schools; growing generations from a parent field part did. **Do:** keep round 0 and grow from the best parent (`INIT=`). ([leg schools])
  reflex L27 (you changed library/bug_density.py) A whole creature can starve on any jittered cloud, even at 1x, while each part passes alone. **Do:** test the creature on jittered clouds at ½x-3x, not only the exact 1x sample. ([
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results of the tests designed in [1035](1035-why-the-field-leg-fails-below-1x-design-and.md). Tools: `library/legwhy.py` (leg alone; `GroupStrip` = arc links), `library/bug_density.py LEGARM=nojit|quad|quadnoself` (leg arms inside the critters bug), `library/placement_probe.py` (any part's own test over jitter-free point placements, point links vs arc links). Raw: `library/results/legwhy/`, `library/results/bug_density/*arm-*`. Inside-the-bug trace by the retrofit thread: PR 289 (`library/legtrace.py`).

**The arms.** *plain*: the shelf runtime (CloudStrip, jitter 0.05). *nojit*: no jitter. *quad* (arc links): the same 8 points per ring at ½x, but each point stands for its arc: a link from point j is the link summed over 5 sub-points spread across j's arc (from a jitter-free cloud at 5x the density), read at the receiver's own place. Same number of neurons, same state, same read-out; only the link weights change. *quadnoself*: quad without the receiver's own arc.

**Inside the bug (toy bug, legs-turn, food per day; 10 worlds per cell; plain numbers from earlier runs on the same worlds).**

| leg | worlds | plain ½x | no jitter ½x | arc links ½x | arc links, no own arc ½x | 1x cloud |
|---|---|---|---|---|---|---|
| half2_s3 A / C | 500000+ | 5.3 / 5.9 | 6.8 / 6.1 | **11.1 / 10.6** | 10.5 / 11.5 | 11.6 / 11.0 (arc 1x A 12.2) |
| half2_s3 A / C | 600000+ | 6.1 / 6.4 | | **11.0 / 11.6** | | 8.9 / 10.3 |
| half2_s3 B (ns 8) | 500000+ | 3.5 | | **8.0** | | 8.8 |
| best_s4 A / C | 500000+ | 5.6 / 5.6 | | **10.7 / 10.4** | | 12.9 / 12.9 (w4) |
| mixinit_s3 A / C | 500000+ | 4.9 / 4.9 | | 5.6 / 5.8 | | 12.9 / 11.9 (w4) |
| mixinit_s3 A / C, ¾x | 500000+ | 5.2 / 5.1 | | 7.5 / 7.8 | | |
| half2_s3 A / C, ¼x | 500000+ | 3.5 / 3.8 | | 2.0 / 2.1 | | |

So for two of three leg checkpoints, ½x with arc links eats as much as 1x, with the same 8 neurons per ring. The neurons were enough; the links between them were wrong. Jitter is not the cause (no jitter: 6.8 / 6.1), and neither is the missing self-arc (quadnoself rescues too). The third checkpoint (mixinit_s3) is only partly rescued, and nothing rescues ¼x.

**The leg alone (12 clouds per cell).** In the 4-segment millipede the field leg walks straight at ½x nearly as well as 1x (13.7 m vs 13.8 m; 12x reference 16.3 m), so the straight walk does not show the loss. Turning does: heading change at steer ±0.5 is 0.44 rad at ½x plain, 0.84 at 1x, 1.55 on the 12x reference; arc links 0.75 at ½x, 1.45 at 1x. Open-loop replay on teacher inputs, error vs the 12x cloud: plain ½x 0.153, 1x 0.124; no jitter ½x 0.098, 1x 0.065; arc ½x 0.069, 1x 0.017. The recurrence is not the story: the leading eigenvalue of the update sits at 0.92-0.97 at every density and arm (a few ½x clouds reach 0.99-1.03).

**Why it is placement and not noise.** Each link is a sum of bumps in distance at 0, 0.4, 0.8 and 1.2 with width 0.3 (`port.py`). On a ring of radius ~0.6, 16 points sit 0.24 apart, inside the width of the bumps; 8 points sit 0.47 apart, outside it. A link read at two point centres is then a coarse sample of a curve that changes faster than the points are spaced, so its value depends on exactly where the points land, and every rotation of the ring is a different discrete operator. That is the retrofit thread's finding (PR 289: at ½x the ring's turn alone moves food from 4 to 14, at 1x every turn gives 11-12) seen from the inside. Above 1x the sample only refines the curve, which is why the loss is one-sided.

**Where it stops working, and why.** At ¼x (4 points per ring) even arc links fail: the ring can no longer hold the leg's state. The 12x leg's state has harmonics above the first; for a 4-point ring, power at harmonics 3, 5, 7, 9 folds into the arrow the port reads at 19-35% of the arrow's own power, vs 1-2% for an 8-point ring (`spec`, three legs). That is the state's own sampling limit, a second and harder floor. mixinit_s3 and best_s4 carry a little more fine angular structure than half2_s3 (power above harmonic 4: 0.09/0.12 and 0.12/0.15 vs 0.09/0.08 per slice), which may be why mixinit_s3 is only partly rescued; this is suggestive, not tested.

**Other parts (8 jitter-free placements, part's own test).** angle_field s1/s2 and nangle_field s1/s2 already hold ½x; placements spread their error a little (angle_s1 0.086-0.122 at ½x vs 0.084-0.094 at 1x) and arc links narrow it (worst 0.111). The field relay at ½x is placement-dependent too (s1 jumps followed 0.58-1.00 by placement, 1.00 at 1x), but arc links do not help it: they fix s1's jumps (0.85 to 0.97) and break s3's 24-slice chain (0.97 to 0.69). wave_invert_field s2/s3: no placement effect. So "below 1x a part behaves like its sample" holds for the leg, the relay and (weakly) the angle cells; arc links are evidence for the mechanism, not a drop-in fix: a part schooled with point links learned that operator, and arc links are a different one.

**Explanation in one line.** A part is trained as a field but run as a sample; below 1x the gap between points is wider than the narrowest link bump, so the links, not the neurons, stop being the field's, and each placement is a different part. Fast closed loops that need a fine response (the leg's steering) show it; slow or saturating parts (wave, angle) mostly do not.

**What this suggests (questions, not tuning).** (1) A part that should be placement-proof must have links no narrower than its sparsest spacing: either school with arc links (the link of a point is the mean over its territory, a geometric rule) or limit the link bumps' width to the ½x spacing. Either is a rule change for the shelf runtime, so it goes to the owner. (2) The state's own floor (¼x) is a different limit: a ring of n points can only carry patterns below n/2 turns. A part meant for ¼x must keep its state in the first harmonic. (3) The retrofit thread's idea of schooling on worst placements trains the part to tolerate its sample rather than removing the cause; arc links remove the cause for 2 of 3 legs without retraining.
