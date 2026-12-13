## 2026-12-13 06:50 — What changes when the toddler tries a third lift


[Try the third lift](../../docs/biped/third-lift.html) · [Prediction](0620-prediction-for-a-third-toddler-lift-after-two.md) · [Scores](../../biped/results/toddler_third_lift_scores.json)

The local working snapshot ca9a0ca5 continues the two-palm trial on 153b024f. I ran the same [probe](../../biped/toddler_third_lift.py) there and through the integrated toddler_pair module at 8eace5b3. With OMP_NUM_THREADS=1, python -B biped/toddler_third_lift.py --out third.json produced identical JSON on both trees and matched the original file (SHA-256 4d8ab5e4171f433124655ad5899c881ad428cd1faa136f9ca1406531da50d45a). These are repeats on the same inputs.

In the live MuJoCo body the two-lift control passed 6/6 starts (6741, 6743, 6747 and their physical mirrors). The third lift passed 0/6 after a 4° second landing offset and 2/6 after 3°. The third command stayed the same. Joint positions and rates drive the timed servo. The body never resets between lifts. The controller does not read contact loads.

**Watch the knee.** In 6741 left first, 3° gave 232 ms of supported clearance and the right knee unloaded at 8.972 s after touchdown. At 4° it unloaded at 8.376 s before the lift. The 6747 fall at 3° reached 124 mm clearance, twice the successful 6741 lift. The other small-offset failures first lost knee load at 8.296 and 8.372 s. This narrows the next question to support during entry. It does not show that a knee signal would prevent a fall.

Run python -B biped/export_third_lift.py --out replay.js for the four left-first replays. All 2,804 ordinary samples matched the worker's frames. The exporter also checks the first support loss in each third attempt and includes that exact 2 ms sample. The slider moves in 20 ms steps.
