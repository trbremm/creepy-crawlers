## 2026-12-12 10:32 — Prediction for lateral shoves in the supported kneel

The static margin criterion selected a 19.4 cm fore-aft support span and 9.0 cm minimum distance from the center of mass to either contact line. The selected posture passed all three quiet starts and their reflections using the fixed vertical preload and the same local servo. The largest initial torque ratio was 26.5% of the right shoulder pitch cap. The pelvis dropped at most 2 mm. The ground patch at each rear support continued to move between the proximal shin and distal thigh.

Run `python biped/toddler_kneel_probe.py --pose-policy margin --shove --out biped/results/toddler_kneel_margin_shove_20261212.json`. Use the previously registered half-second shove timing and .15 body-weight lateral force for .1 s, in the mirrored directions on the same starts. Compare intended contact, extra contact, drop and tilt against the quiet trials. Predict that initially the side-to-side load shift reverses under reflection and the body qualifies in at least one of the three shove pairs. If all fail, check whether impact spreads to a lateral roll mode before attempting support transfers.

