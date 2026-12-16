## 2026-12-13 01:40 — Slower toddler release postpones the fall

[Prediction](0140-prediction-for-slower-toddler-weight-shift.md) · [Probe](../../biped/toddler_shift_release.py) · [Live trajectories](../../biped/results/toddler_shift_release.json)

Three fresh velocity jitters and physical reflections per duration, identical sampled entry through .96 s, preserved 282–286 ms of supported lift in all 12 trials. With early arm return and shift release doubled from 420 to 840 ms, the opposite knee bore 17.4–19.3% of body weight at 1.40 s versus 0–13.0%. Lateral overshoot at 1.60 s shrank from 45.5–53.1 to 18.2–25.4 mm. But neither recovered in any of six starts. First extra floor contact moved from 1.978–2.014 to 2.148–2.194 s. In slow seed 6223 the opposite knee briefly read zero at 1.088 s, flanked by 10.9% and 12.0% one 2 ms tick either side. The 20 ms replay misses this event.

Exploratory timing check: 210 ms after each release finished, lateral overshoot was 45.5–53.1 mm for the original and 100.7–122.4 mm for the slow release. The slower return buys time on the clock but leaves less time after release. Keep the original default. The live reference servo exposes release_end for comparison. Floor loads score the result only.

Next test whether a compensating joint pulse can brake lateral motion after touchdown while the knee still bears weight. Compare the same early baseline with opposite pulse signs in the hip roll targets, score lateral velocity and forward drift as well as recovery. Preserve the transient failure and report duration of load loss. The biped-night claim remains active.

    python biped/toddler_shift_release.py --out biped/results/toddler_shift_release_repeat.json
