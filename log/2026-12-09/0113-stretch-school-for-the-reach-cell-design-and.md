## 2026-12-09 01:13 — Stretch school for the reach cell: design and predictions


Owner (00:11): at full reach the arm "making a little hand instead of using the tip". The shelf reach cell (`multi/cell.json`, 196 numbers, mirror school seed 2, 600 generations) was trained only on curl targets 0.55-1.15 m from the base, hanging in air, 8 segments. Earlier operation attempts to get stretch from it (eigen mirror, blends; `mirror/PREDICTIONS.md`) failed: straight is not reaching.

**School** (`walk/tentacle_toy/mirror/stretch.mjs`, from `school.mjs`): 16 segments, water (as in the game), starting from the shelf cell; ES (pop 16 antithetic, SIG 0.02, LR 0.01, momentum 0.9), keep-if-better every 20 generations on a fixed check of 12 plans (a curl 2 s, then a far target 1.2-1.55 m 2.5 s, scored over the last 1 / 1.5 s); practice targets half far, half curl; left only (the game mirrors right-side targets). 100 generations, seeds 1-3, cloud.

**Baseline** (shelf cell, same exams, 30 targets each, tip error over the last 1 s, median): left 0.8 m 17.9 cm, far 1.3 m 26.3, far 1.45 m 28.9, far 1.55 m 26.9, near 0.35 m 18.5 cm (`mirror/stretch_res_single_1_base.json`).

**Predictions.**
- S1: far exams (1.3-1.55 m) median drops below 15 cm on >= 2 of 3 seeds.
- S2: left 0.8 and near 0.35 get no worse than +3 cm.
- S3: in the game (1 arm, solid, strong tip suckers, 8 games) with the stretched cell and reach 1.6 m, eating >= the current 36.0 per 2 min at 1.45 m.
