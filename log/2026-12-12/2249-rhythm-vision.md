## 2026-12-12 22:49 ? The fly benefits from holding its last direction

[Predictions](2246-prediction-rhythm-vision.md) and [school, weights and replay](../../fly/rhythm_handoff/bearing/README.md).

**Isolated onset.** Hold pair 7073's mean increase at .0211958553. The last detected starting means on a .001 grid were .109, .106 and .110. The original .126273 failed all three. Unequal temporal weights penalize the steady component even without spatial clutter. Setting the previous coefficient to minus the current one kept all 201 copies per seed and reduced 2, 3, 2 misses to zero without extras on the original 10,000 pairs. This is a retrospective control. Keep p1 in flight pending a fresh weak-contrast test.

**Bearing.** Each frozen reader localized 4,999/4,999 new synthetic edges within 15 degrees of the initial target angle and held quiet on 5,001/5,001 pairs. Rotation and mirror checks passed. On fixed reference histories all 46,746 ticks with cadence at least .8 agreed within 15 degrees per reader. This compares gated output with the old sensor, not absolute world direction.

On six fresh mirrored pairs the original and all three replacements captured 12/12, rejected 12/12, passed 12/12 sated and stayed safe 36/36. No bearing gave 0/12 captures. Retire the handwritten bearing update for worker-01 with p1 and s1. Geometry locates the change. Training supplies the shared response and write threshold. The pilot remains handwritten.

**Exploratory controls on those same scenes.** Unit local response with b1's learned threshold also passed 36/36. The quadratic fit appears unnecessary here. Writing every nonzero change gave 5,001 false writes and caught 6/6 without clutter, 0/6 with clutter. In scene 2 the gated fly caught at 1.5955 s. Always writing came no closer than 12.69 cm. Other scene variables covary with clutter. Next toggle only the distractor in scene 2 to isolate its contribution.
