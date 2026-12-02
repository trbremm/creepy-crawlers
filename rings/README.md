# Living rings (synthetic dish + objective pupil)

- `sim.js`: synthetic camera (160 x 120), world (precise XY/Z stage, door bumps, optics drift, Z tilt and magnification), and the living ring (32 cells, one shared 114-number rule per ring type, weighted circle fit after every step).
- `train.js`: `node train.js <pupil|dish> <seed> [gens]` trains one rule with evolution strategies; writes `rule_<which>_<seed>.json` with test errors on 300 fixed frames (stored calibration vs ring vs no neighbours vs no confidence).
- `log.txt`: the 6 runs (3 seeds per ring, 250 generations, about a minute each).
- `page.html` (template) + `index.html` (built, opens in any browser): live view with stored, corrected calibration and the rings; the correction is a recursive least-squares model (camera offset, shift per Z, magnification per Z, pupil offset) fed by the rings.

## Homography version (2026-12-02, afternoon)
- `sim.js` now also has `HWorld` (stage -> image homography, drift = shift + tiny rotation + scale about the image centre, Z within +-100 um) and `ContourRing` (cells on the predicted contour, moving along its normals, weighted similarity fit).
- `train.js` trains contour rings in that world (`hrule_<which>_<seed>.json`, log in `log2.txt`); the page uses `hrules.json` (pupil seed 3, dish seed 2).
- The page's corrector is an RLS similarity on top of the stored homography, fed by (predicted, measured) dish centres; paste your own OpenCV matrix (either direction) plus the camera image size.
