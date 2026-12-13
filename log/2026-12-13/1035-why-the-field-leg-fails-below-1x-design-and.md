## 2026-12-13 10:35 — Why the field leg fails below 1x: design and predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L26 The field leg's ½x loss sits inside the leg's own slices, not its connections, and starts anywhere below 1x (¾x = ½x). **Do:** fix the part's interior, not the port. ([density curve], [debt item])
  lesson L02 A board's gains are tuned around one part's quirks. **Do:** re-school the gains with the new part in the loop before judging a swap (field adders in the biped: ½x fixed, 1x worse until re-schooled
  lesson L22 DAgger rounds never helped the leg schools; growing generations from a parent field part did. **Do:** keep round 0 and grow from the best parent (`INIT=`). ([leg schools])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 09:33: "We need to understand why" (and today: "this is a cognition research, not an engineering project"). So this entry asks for an explanation of the field leg's loss below 1x, not a better leg. Split with the retrofit thread: it traces the leg inside the bug (good vs zero-food clouds at ½x); this entry takes the leg alone. Both write to `debt/research/2026-12-13-field-leg-still-fails-at-half-density.md`.

Lookup said: L26 (loss is in the part's slices, starts anywhere below 1x) is the starting fact; L22 (generations) is why leg_field_half2_s3 is the subject. Nothing on link kernels or quadrature yet.

**What is known.** leg_field_half2_s3 in the bug: ½x 5.3 / 5.9, ¾x 6.2 / 6.0, 1x cloud 11.6 / 11.0, 1.5x 9.0 / 9.8, 2x 10.1 / 10.5 (A / C food, 10 worlds). Port slices at ½x cost little (9.2), part slices at ½x cost most (2.9). Bimodal: at ½x, 3-7 of 10 worlds give zero food.

**Main hypothesis (geometry, before any test): a narrow link kernel is undersampled below 1x.** A link's weight is a sum of bumps in distance d at centres 0, 0.4, 0.8, 1.2 with width 0.3 (port.py). Averaging divides the sum by density, which is a fair estimate of the integral over the field only when the points are closer together than the narrowest bump. On a ring of radius ~0.6, 16 points sit ~0.24 apart (inside the d = 0 bump), 8 points ~0.47 apart (outside it). Above 1x the estimate converges (more points only refine it); below 1x the near bump falls between points and the estimate changes with where they land. That would explain three facts at once: the loss is one-sided (below 1x only), it is inside the part (part slices own their near links; field slices are clamped and only read), and it varies cloud to cloud (bimodal).

**Rivals.** (b) sampling noise of the averaged input, amplified by the leg's recurrence (would grow smoothly as 1/sqrt(m), no cliff at 1x, and would show above 1x only weakly); (c) aliasing in the arrow read-out (8 points read a state with harmonics above 3); (d) the jitter sigma 0.05.

**Tests (leg alone, open loop on recorded teacher inputs, then closed loop in the millipede).**
1. Coupling per point: each part point's summed input weight (row sum of W, the zeroth harmonic) and its first-harmonic gain, at 0.5, 0.75, 1, 1.5, 2, 3x, 20 clouds each, vs a 12x cloud taken as the field's true integral. Prediction: error vs 12x large at ½x and ¾x, small from 1x up.
2. Replay: the leg on recorded teacher input sequences (24 rollouts, 240 ticks) at each density, 20 clouds; output error vs the teacher and vs the 12x cloud; split into gain, offset and residual; the same cloud's error across sequences (placement) vs within (noise). Prediction: ½x error is mostly a per-cloud gain/offset, not noise.
3. Recurrence: eigenvalues of the leg's update Jacobian (part points only) around its rest state, per density. Prediction: the slowest mode moves below 1x (towards 1 or oscillatory), stays from 1x up.
4. Controls at ½x: sigma 0 (rival d); and a quadrature control, the same ½x cloud with each link's weight replaced by its value averaged over the cloud's rotation (each point stands for an arc, not a spot). If the quadrature control walks like 1x, the explanation is the undersampled kernel.
5. Closed loop: millipede walk (leg_walk, 4 segments) per cloud; correlate with the cloud's replay error and coupling error.

What would change my mind: if 12x and 1x clouds also disagree in test 1, or the ½x replay error is mostly within-cloud noise, the kernel is not the story.
