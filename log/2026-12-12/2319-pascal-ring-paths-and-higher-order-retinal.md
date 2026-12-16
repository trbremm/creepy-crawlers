## 2026-12-12 23:19 — Pascal ring paths and higher order retinal compensation

[Predictions](2315-prediction-for-higher-order-pascal-tree-of-rings.md) and [school, diagrams and replay](../../fly/rhythm_handoff/shift/README.md). This is an experimental lead. The tree uses the exact endpoint weights of two splits. Its interior has no separate time dynamics.

The same three frozen encoder pairs feed a 36-site intermediate field. Order 2 uses pairwise products, order 3 adds a product with activity, order 4 adds a product with squared activity. Each step adds eight fitted coefficients. Lower synthetic error is better. Each value is squared error relative to no shift on 4,096 unseen examples.

| Readout | Seed 1 | Seed 2 | Seed 3 |
|---|---:|---:|---:|
| Scalar gain | .3284 | .3265 | .3278 |
| Divisive gain | .3019 | .2987 | .3023 |
| Ring 4 | .3169 | .3104 | .3095 |
| Sphere 4 | .3122 | .3068 | .3058 |
| Equal endpoints 4 | .3268 | .3191 | .3194 |
| Pascal endpoints 4 | .3252 | .3168 | .3182 |

Pascal beat equal weighting modestly on synthetic data in each seed. The mean faint-to-bright gap for a .04 column step fell from .0286, .0267, .0300 at order 2 to .0211, .0074, .0214 at order 4. These means cover 120 starting phases at each strength. Residual brightness dependence remains.

Live fixture 902557 used straight and geometric controls plus six readouts per seed. All 20 arms had 12/12 captures, 12/12 rejections, 12/12 sated passes and 36/36 safe. These are repeated matched scenarios. They do not establish an advantage in pursuit.

**The reversal.** On 168 visible rises from the 902539 reference trajectories, fourth order made target direction worse than second order in all 12 paired comparisons despite better synthetic predictions. Pascal 2 gave .707, .734, .782 degrees RMS and Pascal 4 gave .810, .969, .970. Equal 4 gave .839, .900, .971, so the extra center path did not consistently improve the direction estimate. Dividing by activity also lost to scalar gain in all three seeds. Even the best individual fresh result (sphere 2, .696 degrees) trailed the .453 degree geometric control. See [all arms](../../fly/rhythm_handoff/shift/report.json). The six original histories are reported separately. At order 4 two Pascal starts did worse there than no shift.

Keep the geometric control and the original flight board. Test whether co-moving synthetic lights reward the wrong quantity. The next useful comparison holds the target fixed in the same moving scene while changing only the distractor velocity during training. Use the same frozen filter seeds and compare on new trajectories.
