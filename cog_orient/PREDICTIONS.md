# Orientation school: does the volume's orientation matter? (written 2026-12-05 04:30 UTC, before any run)

Owner's question: does volume orientation matter, do we need a mix (inspired by the inner ear)?

## Task (rebuilt from the write-up; the original cog/ code was not on GitHub or in the synced folder)
- 2D dot, dt 0.05 s, predict the displacement 10 steps (0.5 s) ahead. Error = mean distance.
- Training: start in a box 2 wide, speed 0.3-1.0 in a random direction; half steady, half falls with gravity 0.5-1.5 pointing DOWN. Obs noise 0.005. 40-step episodes.
- Exams: steady, falls, shifted +3, gravity 2.5, speed x2, 80 steps (as before), plus three new orientation exams:
  gravity sideways (0.5-1.5 along +x), gravity diagonal, gravity up.
- Every windowed lobe sees the last 8 frames relative to the newest (the relative lesson is kept fixed, so orientation is the only variable).

## Lobes
- Rules: constant velocity; constant acceleration (quadratic fit, the ideal reference).
- Baselines rebuilt: relative window MLP (2D joint); GRU on absolute positions (24 units).
- Volumes (one shared residual local rule, 20 iterations, 16 channels per cell; 8 past cells take the inputs, 10 future cells start empty; read the last future cell):
  - V1 time line, joint: cells carry x and y together.
  - V2 time line, 2 canals at right angles (x, y): the same rule runs on each 1D projection.
  - V3 time line, 4 canals (0, 45, 90, 135 deg), shared rule, least-squares combine.
  - V4 time x order sheet, 2 canals: a second axis at right angles to time (3 layers), the rule sees its time and order neighbours in separate slots.
  - V5 control: V4's cell count (54) all on one time axis.
  - V6 control: V4 with the neighbour map shuffled (same cells, same degree, no geometry).
  - V7 control: V2 with an untied rule per canal.
  - Leak check: V4 with its input frames shuffled in time at test.

## Predictions (3 seeds)
- P-O1: V4 (time x order sheet) error at gravity 2.5 <= 0.15 in at least 2 of 3 seeds (below the CV rule, relative window and GRU). Reason: a second axis at right angles to time lets one local rule build a difference table, which extrapolates any gravity.
- P-O2: V5 (same cells, one axis) and V6 (shuffled axes) are at least 30% worse than V4 at gravity 2.5.
- P-O3: Gravity sideways: shared-rule canals (V2, V3, V4) stay within 1.5x their own falls error; the joint line V1, the relative window, the GRU and untied canals V7 are at least 3x worse than their falls error.
- P-O4: 4 canals (V3) and 2 canals (V2) are within 20% of each other on every exam: more orientations do not add anything once the axes span the space.
- P-O5: Time-only lines (V1, V2) at gravity 2.5 are within +-30% of the relative window: a single time axis does not extrapolate the size of gravity.
- Leak: V4 with shuffled frames is at least 3x worse than V4 on steady and falls.

## Added after seed 0 (2026-12-05 ~05:00 UTC), before seeds 1-2 and before any V8/V9 run
Seed 0 showed (not yet a result): shared-rule canals at 0 and 90 deg got sideways gravity wrong, because in training the
canals only ever saw acceleration in ONE sign (down). The ear has push-pull pairs: each canal has a mirror in the other ear.
- V8: time line, 4 canals at 0, 90, 180, 270 deg (push-pull pairs), shared rule.
- V9: time x order sheet with the same push-pull canals.
- P-O6: V8 and V9 sideways and up errors within 1.5x their own falls error, in at least 2 of 3 seeds; V2 and V4 not.
- P-O7: push-pull pairs do not help gravity 2.5 (within 20% of V2 / V4).
Also: V1 and V7 failed to train at lr 3e-3 on seed 0; volumes may be re-run at lr 1e-3 (all volumes the same lr, reported).

## Final protocol (fixed 2026-12-05 ~05:20 UTC, before the final runs)
Pilots: lr 1e-3 made every volume stall; starting the rule's last layer at full scale (RULE_INIT=1.0, instead of 0.1) made all
four pilot volumes train. Final: RULE_INIT=1.0, lr 3e-3, 3000 steps, batch 128, seeds 0-2, every volume. The seed-0 pilot
numbers are not used; baselines relwin and gru keep their seed-0 runs (same settings).
