## 2026-12-09 07:59 — Calibration without retraining: design and predictions


Owner (12-09 07:55, this thread): "We still need to improve fundamentals then. Or just have more fundamental parts. And I am interested in
adjustments that don't need retraining, like recalibrating gains for different creatures and scenarios. Using eigen or other methods we developed."

**Question.** The averaged shelf parts are weak at ½x density (relay cord, body wave, arrow adder; fish eats half, fly crashes) and lose a
little at 2x-3x. Can the same frozen parts be recalibrated for a new cloud from geometry alone (no gradient, no new weights)?

**Design** (`library/calib.py`, `CalibStrip`, a drop-in for `port.Strip` / `density.DenseStrip`). Three calibrations, alone and combined:
- `deg`: degree normalization. Each listener's links are scaled by (its window mass in the exact 1x part) / (its window mass in this cloud),
  instead of the global 1/m. At ½x a random half of each ring is kept, so the real neighbour mass of a point scatters around m; this makes
  every point hear what it heard in school (graph random-walk normalization, D_ref D^-1).
- `ring`: ring-mode port. Read the arrow (2 numbers) by fitting the slice's activity with the ring's low Fourier modes (1, cos, sin, cos 2,
  sin 2) on the points that exist and applying the trained 1x read-out to the fitted pattern. Identical to the trained read-out at 1x and
  for exact copies; at ½x it removes the tilt and shortening from the missing angles.
- `spec`: one scalar gain on all links so the leading eigenvalue (spectral radius) of the link matrix among the part's points equals the
  exact 1x part's. (First tried: matching the radius of the one-tick Jacobian at rest; that radius is not monotone in the gain, because the
  rest state moves, so bisection fails. Dropped before any test.)

**Tests** (part alone, the shelf tests): relay_avg_s1-3 (chain 12, 24, joins every 4; share of slices followed, RMSE < .25), wave_body_avg_s1-3
(alone 12, 24, ports every 6; followed and tail amplitude), arrow adder sum_avg_s1-3 (RMSE sum and difference). Densities ½, ¾, 1, 2, 3, jitter .05
off 1x, 3 independent clouds per density, the same clouds for every mode. Baseline mode `avg` = today's shelf strip.

**Predictions** (written before the full run; one smoke draw seen: relay_avg_s3 at ½x, deg+ring+spec was WORSE, .33 vs .83 followed on 12):
1. All modes equal `avg` at exact 1x (by construction; check).
2. `deg` helps at ½x (most), little change at 2x-3x (copies already have near-exact mass).
3. `ring` helps the adder at ½x (one ring is read directly) and changes little for chains.
4. `spec` gains stay within 0.8-1.25 and help less than `deg`.
5. No mode brings ½x up to the 1x numbers; I expect half the gap closed at best.

**Added before the creature run (08:40).** Results of the part tests are in the next entry. Two calibrations that do work on parts were added:
`probe` (one read-out scalar chosen so the part's arrows in this cloud match its own exact-1x arrows under the same random held inputs; no
teacher) and, for the fly's bearing eye, `EYECAL=1` (one scalar so that the eye's mean arrow length on 72 static fruit scenes is 1, the
port's spec). Measured eye gains: 1.17-1.52 at 1x-3x (the eye's arrow is 0.66-0.85 long), 1.35-2.65 at ½x.
Fly run: `ADDERS=part SEEDS=1,2,3 MS=1,2,3,0.5 WORLDS=10` in four arms: shelf / `CALIB=avg+probe` / `EYECAL=1` / both.
Predictions: (6) EYECAL raises fruit at 1x from ~20 toward the perfect-eye board (25.1), at least +2 per seed; (7) CALIB alone changes 1x
by < 1 fruit (the probe gain at 1x is ~1) and adds 0.5-2 at 2x-3x; (8) neither rescues ½x (crashes stay).
