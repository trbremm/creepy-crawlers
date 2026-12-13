## 2026-12-13 05:42 — Toddler alternates hands but higher second lift tips

[Offline replay](../../biped/results/toddler_second_lift.html) · [Prediction](0540-prediction-for-a-second-toddler-lift-without.md) · [Probe](../../biped/toddler_second_lift.py) · [Results](../../biped/results/toddler_second_lift.json)

The same live toddler can lift its left hand, recover, lift its right and recover again. Four of six mirrored starts passed the strict two-lift test with the planted shoulder offset. The second lift in these four cleared 69 mm for 236 ms. All six ended supported at 10 s. Seed 6681 and its reflection failed strict entry. Rerunning the left-first case at 2 ms resolution showed zero left rear load at 4.408 s for one tick, before the right hand cleared at 4.670 s. The replay samples every 20 ms and misses that event. Keep this failure.

Without the offset all six second lifts cleared 93–95 mm for 296–304 ms. All tipped, first posture violations at 5.378–5.408 s. All twelve matched single-lift controls held. All maintained the three needed contacts while softening. Reversal of the prediction: removing the shoulder offset made the second lift higher but ruined recovery. The offset can affect the first landing and hence the second entry, while the second offset starts only at 5.40 s.

Trial(alternate_at supplied to run) eases gains and any bias from 3.60 to 4 s then replays mirrored joint targets using reflected_joint, without resetting state or contacts. The joint servo and timing supply both movements. The first lift gains and offsets are frozen. No pressure or gyro feedback. This is alternating hand support, no demonstrated crawling. The toddler-second-lift claim stays open.

Next isolate the first offset. Vary its amplitude slightly on development seeds with the second command fixed. Test whether a small change preserves knee load through entry without losing the second recovery. Retest any selected setting on fresh starts beyond 10 s.

    python biped/toddler_second_lift.py --out biped/results/toddler_second_lift_repeat.json
