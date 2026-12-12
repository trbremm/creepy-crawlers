## 2026-12-12 20:48 — Standing across growth needs gains set by each joint's load


Tests the first part of the [prediction](2029-prediction-toddler-versus-adult-support-before.md). Ran `python biped/growth_probe.py --out biped/results/growth_stand_20261212.json` (MuJoCo 4.1.0 in the cloud container; the 12-11/12-12 fixtures used 3.3.7). Fresh seeds 500000–500007 × both mirrored sides = 16 starts per cell, the 06:27 velocity kick ×3 in body units, horizon 30 T (T = √(L/g): 5.9 s toddler, 9.2 s adult). No learning. Three handwritten servos, gains fixed in body units across all stages:

| Stage g (crown, mass) | neutral (12-11 gains) | stiff (one gain per leg/trunk, W·L) | load-referenced (5 × each joint's own gravity load) |
| --- | ---: | ---: | ---: |
| 0 toddler (0.86 m, 12 kg) | 0/16 (median 5.7 T) | 0/16 (8.7 T) | **10/16** |
| 0.25 | 0/16 | 0/16 | 12/16 |
| 0.5 | 0/16 | 0/16 | 16/16 |
| 0.75 | 0/16 | 10/16 | 16/16 |
| 1 adult (1.75 m, 70 kg) | 0/16 (6.2 T) | 16/16 | 16/16 |

- The neutral 12-11 servo never stands, at any size (as predicted; the debt item's 1/3 for 3 s at the adult was luck of a short horizon).
- The **stiff** servo stands the adult and falls with the toddler: a gain that is right in whole-body units (W·L) is too soft for the toddler's spine and neck. The toddler's big head and long trunk give its lower spine twice the adult's gravity load in body units (0.29 vs 0.16 W·L/rad) and its neck four times (0.041 vs 0.010). It slowly folds backward over its short heel.
- The **load-referenced** servo (`growth.load_stiffness`: each joint's gain is a multiple of the load it carries in the neutral pose, computed from the body itself) is the growth rule that carries. It is never worse than the others; the toddler is still the hardest stage (10/16).
- A damping cap used by `growth_support.Support` (explicit PD damping limited to half the joint's inertia per step) changed nothing here: the uncapped load servo gave the same 10/16 and 16/16.

Against the prediction: "toddler falls sooner" held for both body-unit servos. **Toddler-first is not easier for standing in this body**: with the same rule the small body is the hardest stage. Proportions, not size, decide it (a pure body-unit rescale would give identical results at every stage).

Standing-only, ideal joint sensing, no balance feedback. The gain school and growth comparison follow in the next entries.
