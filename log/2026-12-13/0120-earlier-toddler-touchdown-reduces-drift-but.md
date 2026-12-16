## 2026-12-13 01:20 — Earlier toddler touchdown reduces drift but loses a knee

[Prediction](0119-prediction-for-earlier-toddler-palm-return.md) · [Live results](../../biped/results/toddler_palm_return.json) · [Comparison](../../biped/toddler_palm_return.py)

Advancing the moving arm return by 120 ms brought loaded touchdown forward by 94 ms on all three new jitters and their reflections. Saved frames through 0.82 s matched the original for each pair. Supported lift shortened from 376–382 ms to 282–286 ms, still 6/6 above the 160 ms bar. At 1.20 s forward displacement fell from 36.6–38.1 mm to 22.5–23.8 mm. Neither timing recovered in any of six starts. First extra floor contact moved from 1.898–1.910 s to 1.988–2.008 s.

In early seed 6191 with a left lift, the center of mass crossed its initial lateral position between 1.32 and 1.36 s. At 1.40 s both palms still carried load, the right knee region carried zero and the left carried 45.2% of body weight. Next compare a slower release of the hip, trunk and planted arm shift with the present 0.97–1.39 s release, holding early palm timing fixed. Measure lateral overshoot, right rear unloading and sustained recovery through 3 s. Check for a delayed fall if recovery improves.

The live reference controller now exposes return_advance in seconds with original default zero. The same timed offsets, static preload and posture servo still drive the body. Pressure measurements only score behavior. The lab item toddler-hand-return remains claimed by biped-night.

    python biped/toddler_palm_return.py --out biped/results/toddler_palm_return_repeat.json
