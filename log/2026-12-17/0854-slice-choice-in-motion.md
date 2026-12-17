## 2026-12-17 08:54 — Slice choice in motion

[Prediction](0848-prediction-for-live-slice-choice.md) and [full replay](../../chorus-choice/README.md).
Lead by codex:b047. Reused the probe geometry (L233), live rolling twin and
a separately schooled port per delay (L164). L50's fixed direction gets half.

All layouts got 576/576 first commands at four ticks. At 22, first-slice
input got 402 and ended on the intended side 358 times. Flat got 323/307,
matched-link flat 301/303 and every-slice input 318/305. The long-delay
prediction held on each seed. The weak case was seed 72 with R² .095.
Swapping just the field reversed 114/288 first directions and 70 final
sides. Erasure removed all paired differences. Muting feedback changed
commands without hurting the total. The volume kept reading the next
flash as the ball rolled. Does a more persistent action help, or just
extend the mistakes? No autonomous timing or online adaptation tested.

All 24 rows replayed in fresh processes, including a restart from frozen
ports and pre-release activity. See [the pool](../../debt/pool/2026-12-17-first-slice-drive-improves-22-tick-motor.md).
