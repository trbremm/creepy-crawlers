## 2026-12-08 18:09 — Chiasm test (plan rev. 2 step 3): design and predictions


Owner "Yes" (18:07, via the project chat) to starting step 3 of `vision/PLAN.md` revision 2.

**Question.** The one-ring bearing eye has a handedness: right at its trained size (N = 12: 3-6 deg) and wrong elsewhere (N = 6: 65 deg,
N = 32: 51-57 deg, 0 of 3 seeds within 15 deg; `results/bearing_test.json`). The mirror-paired eye (the ring run on the scene and on its
reflection) cured it (2-4 deg at N = 8-32; N = 6 still bad; `results/bearing_test_mir.json`), at twice the cost. Does a stack with one
crossing between its layers (the insect chiasm) remove the handedness without running the eye twice?

**Code.**
- `vision/stack.py`: new `mirror=[...]` per layer. A mirrored layer lays its part out as a mirror image: point offsets along the ring
  negated AND the directional listener curve G negated (the link law `G * dz/d` is itself handed; flipping positions alone is not a
  mirror). Checked: a mirrored layer on the reflected scene, read back reflected, equals the plain layer to 2e-7.
- `vision/chiasm.py`: bearing school (scenes and teacher from `bearing.py`) on stacks, density-averaged links, `CURR=500` steps at density 1
  then density from {0.5, 1, 2}; 3,000 steps, N = 12. Tests at density 0.5 / 1 / 2 / 3 (jitter), N = 6, 8, 12, 16, 24, 32, 1 and 2 blobs:
  median error, share within 15 deg, signed mean error (bias), arrow length / strength.

**Arms** (seeds 1, 2, 3 each, 15 runs, cloud CPU, 4 at a time):
- `one`: one ring (the old bearing eye under the rule).
- `mirpair`: the mirror-paired ring (reference).
- `stack`: two layers, own parts, relay port (layer 1 column hears layer 0's same column one tick late), no crossing.
- `chiasm`: as stack, layer 1 mirrored.
- `tied`: chiasm with one part used for both layers (layer 1 = layer 0's part, mirrored).

**Predictions.**
- P1: `one` repeats the old failure under the rule: fine at N = 12, > 30 deg median at N = 6 and N = 32 in at least 2 of 3 seeds.
- P2: `mirpair` is fine (< 6 deg) at N = 8-32 in 3 of 3, density 1-3.
- P3: `stack` (no crossing) behaves like `one` off size: it has the same handedness, only deeper.
- P4: `chiasm` lands between: better than `stack` off size, but not as good as `mirpair`, because two different parts in a row do not
  cancel each other's handedness exactly (only a pair run on both orders would). I expect within 15 deg at N = 8-24 for 1-2 of 3 seeds.
- P5: `tied` is the best stack: one part and its mirror image in a row; within 15 deg at N = 8-24 in 2-3 of 3 seeds, but still a
  bias that grows with distance from N = 12 (it is not exactly symmetric).
- P6: half density costs bearing less than motion (bearing needs no fine neighbour timing): within 15 deg >= 0.7 at N = 12 for mirpair.
