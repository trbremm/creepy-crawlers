## 2026-12-13 03:22 — Toddler knee pressure leads palm warning after landing

[Prediction](0320-prediction-for-knee-and-palm-warning-during.md) · [Probe](../../biped/toddler_landing_warning.py) · [Live local readings and fixed replay](../../biped/results/toddler_landing_warning_local.json)

Three new jitters and physical mirrors on the planted shoulder reference. Simulated local wide knee and palm touch matched the floor diagnostic within 6e-17 body weight before posture violation at 20 ms samples. Starting at 1.8 s the first three consecutive samples with the returning side heavier by .08 body weight ended at 2.30, 2.00 and 2.12 s for knees and 2.96, 2.46 and 2.70 s for palms. The knee lead was 460–660 ms on all six. At 6413 the knees gave 1.01 s before posture violation.

All three frozen adder placements replayed these local inputs with knee timing 20–40 ms late and palm timing within 40 ms. Straight and double seam outputs were identical. Raw single orientation was asymmetric (peak x swap residual .1184 field units). Pairing direct and reversed local inputs and taking half the signed difference restored exact x reversal and y invariance under physical swap in these trials. The first exploratory file toddler_landing_warning.json paired mirrored runs. The linked corrected file uses only each run's own readings, same warning times. The new ShelfPressure.pairs readout matched all 36 replay warning pairs in a separate streaming check. Trial(touch=True) now carries the local sensors. No pressure signal drove the body yet.

Surprise: all six quiet controls themselves violated posture at 3.816–3.900 s. No knee warnings in the tested direction, two palm warnings at 3.62 s. The quiet body has no returning hand, so the assigned direction is arbitrary. This is evidence for earlier warning on this landing, not general fall detection. Next separate quiet drift from landing drift and test signed lower spine feedback from rear pressure versus reversed and disconnected in the moving body. Keep paired loads separate. Claim remains open.

    python biped/toddler_landing_warning.py --out biped/results/toddler_landing_warning_repeat.json
