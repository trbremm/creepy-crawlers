## 2026-12-13 02:42 — Toddler shoulder return clears three seconds then falls

[Six-second offline replay](../../biped/results/toddler_long_return.html) · [Arm prediction](0240-prediction-for-coordinated-toddler-arm-landing.md) · [Search](../../biped/results/toddler_arm_search.jsonl) · [First comparison](../../biped/results/toddler_arm_landing.json)

The moving arm received two smooth target offsets peaking at .90 and 1.11 s, both gone by 1.39 s. The posture servo and preload are still scaffolds. 32/200 development candidates passed the sampled lift and recovery criteria on jitter 101. The search scores 20 ms samples over 3 s. The fresh trials check every 2 ms. No floor information drives the servo.

On seeds 6331, 6333, 6337 and physical reflections the early baseline passed 0/6, selected combined arm 2/6, and the same shoulder targets without the elbow adjustment 6/6. All preserved supported lifts of 240 ms or longer. Shoulder alone left 57–58 mm horizontal hand error at 1.40 s against the starting knee-relative position versus 109 mm early and 48–49 mm combined. All missed the 40 mm prediction. The closer footprint did worse. The shoulder-only arm was selected for further testing after seeing these results.

[Duration prediction](0241-prediction-for-delayed-toddler-falls-after.md) · [Long comparison](../../biped/results/toddler_long_return.json)

The new 6351, 6353, 6357 and reflected starts gave shoulder alone 4/6 at 3 s and 0/6 at 6 s. Baseline passed neither. Seed 6351 passed at 3 s then exceeded posture limits at 3.012 s. First extra floor contact moved from 1.978–1.996 to 3.326–3.552 s. The longer observation overturns an apparent recovery. Keep the biped-night claim open and the original controller default. Reuse the shoulder correction in toddler_long_return.py as a delayed-fall control. Next measure the early direction of drift after touchdown and whether a small change to the planted shoulder can counter it across the full six seconds. Include more than one development jitter.

    python biped/toddler_arm_landing.py --search biped/results/toddler_arm_search.jsonl --out biped/results/toddler_arm_landing_repeat.json
    python biped/toddler_long_return.py --out biped/results/toddler_long_return_repeat.json

A new search path repeats development. The duration probe reads the archived first comparison.
