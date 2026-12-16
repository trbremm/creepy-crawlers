## 2026-12-13 02:01 — Toddler hip pulse slows the swing only while rising

[Prediction](0200-prediction-for-a-toddler-hip-brake-after.md) · [Live probe](../../biped/toddler_hip_brake.py) · [Results](../../biped/results/toddler_hip_brake.json)

The negative pulse briefly slowed the swing, then gave it back. In seed 6251 the 20 ms replay shows lateral speed toward the returning hand at 1.18 s of 15 mm/s versus 91 without a pulse and 164 with the reverse sign (centered over 40 ms). At 1.42 s it was 218 versus 172 and 161. This transient comparison is exploratory.

All three seeds plus physical mirrors retained 282–286 ms of supported lift, with sampled histories identical through 1.02 s. At the predicted 1.34 s endpoint the negative pulse increased speed on two of three pairs, 167–182 mm/s versus 168–172. At 1.60 s it reduced lateral overshoot by 2.5–5.4 mm and forward drift by 0.4–1.9 mm. But the opposite knee's longest continuous spell at or below 1% weight from touchdown until 1.60 s rose from 8–10 to 14–22 ms. The returning side's knee also lost load for 18–22 ms total versus zero. Positive pulse increased lateral overshoot to 57–67 mm versus 47–54 and brought extra floor contact forward by 58–64 ms. Recovery 0/6 in each arm.

The optional hip_pulse target stays at zero by default. The timed servo remains a reference. Next check whether a contact geometry change after landing defeats the original static preload. Compare actual settled contact locations against the initial tuck at matched joint targets. Test whether a small adjustment to the planted arm during return can restore the original footprint and reduce drift. The biped-night claim remains active.

    python biped/toddler_hip_brake.py --out biped/results/toddler_hip_brake_repeat.json
