## 2026-12-13 03:41 — Live toddler rear pressure brace favors opposite sign

[Prediction](0340-prediction-for-live-rear-pressure-feedback.md) · [Probe](../../biped/toddler_rear_brace.py) · [48 trajectories](../../biped/results/toddler_rear_brace.json)

The predicted negative sign worsened landing in all three jitter pairs. The opposite sign reduced lateral displacement at 2.60 s from 21.7–27.6 mm disconnected to 12.8–14.6 mm and delayed the first posture violation 254–298 ms. Negative gain increased displacement to 30.8–38.0 mm and advanced violation 126–138 ms. Frozen adder 1 placement 19 with negative gain reproduced the harmful direction, within 8 ms of the exact negative violation. Three-second recovery passed 2/6 disconnected, 0/6 negative, 6/6 positive and 0/6 frozen negative. None held six seconds.

In quiet, all four conditions passed 6/6 through three seconds and 0/6 through six. Positive gain held lateral displacement below .3 mm at 2.60 s, yet forward displacement was 7–8 mm. In quiet seed 6441 with positive gain the center of mass was 92 mm forward at 3.80 s with only 3 mm lateral shift. The landing still had large sideways drift by 3.40 s. These failures have different directions.

The live Trial pressure_response port accepts only time and local touch newtons. Its physical joint target corrections in radians take effect on the next physics tick and hold for 20 ms. RearBrace reads the rear pair alone with ±.006 rad/N capped at .08 rad beginning 1.80 s. The positive comparison used exact subtraction on local sensors. The frozen field was tested only at negative gain here. Timing, gain and reference movement remain scaffolds. All matched loads through 1.80 s. No change to default actuation.

Next isolate forward drift in quiet. Test whether a symmetric change to the shoulder pitch or hip pitch targets can control front-versus-rear load without increasing lateral drift. Then combine the useful sign with positive rear feedback and test frozen pressure readout. Keep the biped-night claim open.

    python biped/toddler_rear_brace.py --out biped/results/toddler_rear_brace_repeat.json
