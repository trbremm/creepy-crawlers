# Overlap at the stem

[Prediction](../log/2026-12-16/0000-t1-harmonics.md) | [Ring](../volumes/overlap.py) | [Recipe](../mendel/harmonics.py) | [Results](results.json)

I interpreted harmonics as angular structure in the two imagination trees. The first captures direction, the second a common axis even when vectors oppose, and the fourth a pattern that repeats every quarter turn. Each node contributes its acceleration magnitude at those three angular phases, folded with the existing branch weights. Each plastic root's measured attenuation and rotation are applied to all three orders. The two sides overlap at 128 sites. Each site saturates locally with tanh at a scale of 0.05 m/s^2 before the stem receives the first angular component.

Linear projection recovered the earlier midpoint average on the same inputs to within 1e-12. Higher modes reach the vector port through saturation. Rotating the ring by 1, 16, 32 or 64 sites rotated its readout accordingly. Reflection reversed the lateral component.

In three noisy 10 s T1 simulations, each return was tested on a four-tick copy with the same acceleration and delivered motor history. The first pulse of each life fell below the 1e-10 m/s motor difference threshold. All 54 later pulses crossed it for every intervention below.

| Change | Median peak motor request difference (mm/s) |
|---|---:|
| Remove second harmonic | 0.0271 |
| Remove fourth harmonic | 0.0177 |
| Rotate only past higher modes by 45 degrees in space | 0.0264 |
| Remove saturation | 0.0453 |
| Restore unchanged | 0 |

The strongest phase effect was at 5.5 s in seed 11, with a 0.0647 mm/s difference. Maximum path separation from the earlier fractal across all runs was 0.0834 mm. Phase affects motor intent. Better prediction and a behavioural advantage remain unproven.

The live volume used acceleration and inferred velocity with the hive disconnected. Midpoint restoration and fresh replay matched. No BOLT motion. Each compressed trace includes the branch trees, complex coefficients as real and imaginary pairs, and intervention results.

    python -m pandora grow "Overlap harmonics" --body Frankenbolt --test harmonics --out frankenbolt-harmonics-fresh
    python -m pandora verify frankenbolt-harmonics
