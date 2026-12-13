## 2026-12-13 04:20 — Does the band-pass lamina still dip at double density on the same images


The [lead](../../debt/pool/2026-12-13-a-band-pass-lamina-target-x-lp5-x-keeps-a-one.md) changes both the pictures and the density. Also, oppose.sign_acc reports the best of four offsets. Replay one fresh batch (seed 413297, 96 worlds of 140 ticks) at every density, with column offset fixed at zero. I expect all three frozen band-pass seeds to beat glam_s2 at 1×–3× and the dip at 2× to shrink to under two percentage points relative to 1×. A persistent dip would point back toward sampling. Test ½× separately. Compare the raw image and ideal one-tick code with the same hand detector. The scorer sees the true location. This tests direction at a known place, without a live body or a learned locator.

## Results

On 7edac732, from vision/ with TGT=bp, I called the original frozen test directly to avoid overwriting training histories.

```
python -B -c "import sharplam as s; print(s.test('glam_s2',2)); print([s.test(f'glam_bp_s{i}',i) for i in [1,2,3]])"
```

All twelve direction scores matched the saved values. Seed 3 at 3× scored **0.696**, below the 0.70 bar before rounding. All three missed at 2×. The auxiliary noisy target errors varied slightly. I did not repeat training.

On 11a97a11 run [python -B vision/lamina_matched.py](../../vision/lamina_matched.py) for the [matched results](../../vision/results/lamina_matched.json). These are fractions of correct direction signs over 120 scored ticks per scene, with jitter seed 5. The nearest column tied the best of four offsets in every row.

| Density | Old glam_s2 | One-tick retraining, seeds 1–3 | Band-pass seeds 1, 2, 3 |
| --- | --- | --- | --- |
| ½× | .572 | .574–.584 | .679, .676, .676 |
| 1× | .559 | .569–.578 | .648, .642, .639 |
| 2× | .559 | .574–.579 | .646, .644, .639 |
| 3× | .558 | .569–.578 | .647, .642, .638 |

The biggest 1× to 2× change was 0.27 percentage points. The dip did not repeat on these pictures. Raw image .7044, ideal one-tick code .5582. Changing the code helps even against the three models retrained on fine detail. This comparison does not isolate noise as the cause or establish that ½× is best. Try more layouts before choosing a density.

These frozen vision.Stack columns use density-averaged links. Each takes brightness and emits a scalar per column. All six retrained models share a glam_s2 warm start. The hand detector applies its own temporal filter. No compiled shelf part, learned locator, or live flight claim follows.
