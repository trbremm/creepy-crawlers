## 2026-12-13 04:22 — Toddler gyro keeps its sign when pressure trends reverse

[Reference prediction](0420-prediction-for-toddler-neutral-load-measured.md) · [Live comparison](../../biped/toddler_landing_reference.py) · [24 trajectories](../../biped/results/toddler_landing_reference.json)

After landing, palm sum minus knee sum averaged −13.38 to −10.93 N at 1.50–1.70 s. Recentring the same filter there reduced 2.60 s forward displacement by 5.9–6.2 mm versus the quiet calibration. Versus zero pitch the benefit was only 0.31–0.83 mm and posture violation changed by −4 to +10 ms. Reversing gain worsened drift versus zero. All four arms held through 3 s on three fresh jitter pairs and none through 6 s. In the zero pitch controls the pressure difference decreased .47–1.25 N as the body moved forward 5.6–7.8 mm between 100 ms sample windows. The optional local_landing calibration remains a scaffold. Keep positive rear feedback without pitch as the comparison.

[Gyro prediction](0421-prediction-for-head-gyro-during-toddler-drift.md) · [Live observation](../../biped/toddler_drift_gyro.py) · [12 trajectories](../../biped/results/toddler_drift_gyro.json)

On new seeds 6541, 6543, 6547 plus physical mirrors, mean head pitch rate from 1.80 through 2.60 s was positive during both quiet drift (+.0281–.0283 rad/s, 3.0–3.4 mm forward) and landing (+.0491–.0776 rad/s, 5.9–7.7 mm forward). The palm-minus-knee trend was positive in quiet and negative in landing. Physical swap reversed gyro x and z while preserving y to 1e-8 rad/s. Trial with touch now records head gyro at the sensory tick. Only local knee pressure drove the lower spine, alongside the timed reference servo. No gyro feedback yet.

Next compare both signs of smoothed head pitch rate driving symmetric shoulder pitch in the same living simulations. Check saturation and whether the correction creates its own gyro signal. Include a backward motion control before treating positive rate as evidence of direction. The biped-night claim remains open.

    python biped/toddler_landing_reference.py --out biped/results/toddler_landing_reference_repeat.json
    python biped/toddler_drift_gyro.py --out biped/results/toddler_drift_gyro_repeat.json
