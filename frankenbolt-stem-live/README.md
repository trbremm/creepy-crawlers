# Where should the harmonics meet?

[Prediction](../log/2026-12-16/0000-t1-stem-harmonics.md) | [Reader](../mendel/stem_modes.py) | [Stem tissue](../volumes/lobes.mjs) | [Results](results.json) | [Comparison](compare.py)

The two plastic trees still supply separate angular spectra of orders 1, 2 and 4. In this child each of 16 existing stem contacts samples both spectra at its own orientation. Local saturation uses the same scale as the earlier 128-site ring. The waveform enters the recurrent tissue directly. The live path still computes the earlier ring for evaluation only.

In each four-tick replay the state, acceleration and delivered motor copies were fixed. Rotate the higher modes of the past side by 45 degrees in space while leaving the first mode untouched. Compare the peak motor request change against each arrangement's own unshifted counterpart. The count threshold is 1e-10 m/s.

| Arrangement | Responses | Median peak change in mm/s |
|---|---:|---:|
| Original 128-site ring reduced to a vector | 54/57 | 0.02635 |
| 16 stem contacts reduced to a vector | 54/57 | 0.02643 |
| 16 stem contacts retained separately | 57/57 | 0.02549 |

The extra responses occurred at 0.5 s in each life, only 0.000021 to 0.0000245 mm/s. Keeping the spatial pattern matters here. The stem response exceeded the original on 37 of 57 matched pulses, with a slightly smaller overall median. Restoring unchanged inputs gave zero difference.

In three closed-loop ten-second noisy twins, pooled next-acceleration vector RMSE changed from 0.03967 to 0.03899 m/s^2. Seed 11 accounted for almost all the difference. Motion changes later sensory targets, so this is weak evidence for prediction quality. Maximum separation from the earlier path was 0.083 mm. Both versions replayed exactly with the hive disconnected. No hardware run.

    python -m pandora verify frankenbolt-stem-live
    python frankenbolt-stem-live/compare.py
