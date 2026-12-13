## 2026-12-12 22:43 — Retinal pulses reach the learned cadence reader

[Prediction](2241-prediction-for-retinal-pulse-detection.md) · [school and frozen port](../../fly/rhythm_handoff/retina/README.md)

A single neuron learned opposite temporal weights in 3/3 starts. Current-frame controls made 2,499, 2,509 and 2,519 mistakes in 10,000 independent synthetic pairs. Two frames gave 2, 3 and 2 mistakes, all missed rises. Pair 7073 moved from .12627 to .14747 mean brightness and fooled all three.

Six fresh mirrored pairs covered three flight boards, moving lights, a kick, steady clutter present or absent and contrasts .65 and 1. Each seed recovered 840/840 rendered onsets on their exact tick with no extras across 100,800 ticks, both replaying reference rings and driving the body. These are matched histories. All logged flight outcomes matched the original detector with s1 cadence. Per seed, 12/12 captures, 12/12 rejections, 12/12 sated, 36/36 safe. With pulses disconnected, 0/12 hungry captures. First food flight saw 59, 110, 263 and 314 ms edges and caught the light at 1.6605 s.

Retire pulse detection within this board. The visual bearing and pilot still use rules. A next question is whether a weak rise disappears because averaging merges it with steady clutter. Hold the rise fixed and vary only the steady background.
