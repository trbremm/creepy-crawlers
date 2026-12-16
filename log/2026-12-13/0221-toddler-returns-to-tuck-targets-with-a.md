## 2026-12-13 02:21 — Toddler returns to tuck targets with a different footprint

[State prediction](0220-prediction-for-toddler-landing-geometry-versus.md) · [Live state probe](../../biped/toddler_landing_state.py) · [State results](../../biped/results/toddler_landing_state.json)

At 1.40 s, the exact same tuck targets produced different support layouts. Across three new jitters and physical mirrors the returning palm contact centroid was 154–156 mm farther forward and 45–48 mm inward versus quiet, relative to the knee midpoint. The hand landmark itself was 105–107 mm farther forward and 29–31 mm inward. The planted hand also moved 16–17 mm forward. Contact centroids are geometric averages over current patches. The contacts can change along the hand.

Quiet held 6/6. Early return cleared the hand for 282–286 ms but recovered 0/6. In matched diagnostic trials clearing all velocities and solver warm start once at 1.40 s delayed extra contact from 1.986–2.004 to 2.250–2.266 s and recovered 0/6. Momentum alone cannot explain the fall. The remaining pose and support changes have not been separated. The reset is only a test intervention.

[Placement prediction](0220-prediction-for-retracting-the-toddler-hand.md) · [Live placement probe](../../biped/toddler_palm_placement.py) · [Placement results](../../biped/results/toddler_palm_placement.json)

Across three further jitters and reflections, a -20 degree moving shoulder pitch pulse reduced forward hand displacement from the initial tuck at 1.40 s to 62–64 mm versus 104–105 mm without it and 144–145 mm with +20. Negative pitch also advanced touchdown 28 ms, so the comparison mixes timing and placement. It retained 254–258 ms of lift but delayed the fall only 12–34 ms. All three conditions recovered 0/6. The reference servo exposes placement_pitch with zero default. No new learned control.

Next use the remaining airborne interval to coordinate elbow extension and shoulder pitch, targeting a return near the starting hand position. Search on development only and include the whole 3 s recovery in the objective. Retain the original lift and early baseline. The biped-night claim remains active.

    python biped/toddler_landing_state.py --out biped/results/toddler_landing_state_repeat.json
    python biped/toddler_palm_placement.py --out biped/results/toddler_palm_placement_repeat.json
