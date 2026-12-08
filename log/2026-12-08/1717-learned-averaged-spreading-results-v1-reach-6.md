## 2026-12-08 17:17 — Learned averaged spreading: results (v1, reach 6 cm) match the hand kernel at 1.25-2.5 cm but sag at 5-8 cm; v2 with reach 12 cm, predictions



Results of the plan in LOG 16:48 (`walk/tentskin_avg.py`, v1: reach 6 cm). Cloud, 3 seeds per arm, about 2 min training each. Raw: `walk/results/feel/tskinavg_quality.json`, `tskinavg_boards.json`; logs in `walk/results/feel/logs/`.

**Skin alone** (200 touches per spacing, regular and jittered places; averaged arm): the side is right on 99.5–100% and the peak is within 10 cm on 91–98% at every spacing from 0.83 to 8 cm, with or without jitter. But the spot's height sags at coarse spacings: mean peak 0.89–0.94 at 0.83–2.5 cm, 0.66–0.78 at 5 cm, 0.56–0.70 at 8 cm (designed 1.0; drum skin 0.95–1.02). False arrows: 0.006–0.011 for seeds 1 and 2, up to 0.033 for seed 3.

**Boards** (held, 300 touches, plain-arrow ES bend cells; per averaged skin seed, mean of the 3 receivers; drum = hand-written kernel, LOG 15:13, mean of everything):

| Segments | Spacing | Drum | Averaged, seeds 1 / 2 / 3 | Summed control, seeds 1 / 2 / 3 |
|---|---|---|---|---|
| 16 | 1.25 cm | 84 | 82 / 85 / 65 | 72 / 73 / 81 |
| 16 | 2.5 cm | 85 | 82 / 85 / 83 | – |
| 16 | 5 cm | 84 | 73 / 74 / 47 | 36 / 46 / 35 |
| 16 | 8 cm (outside band) | 82 | 35 / 43 / 28 | – |
| 24 | 1.25 cm | 70 | 70 / 70 / 42 | 67 / 53 / 63 |
| 24 | 2.5 cm | 71 | 71 / 70 / 68 | – |
| 24 | 5 cm | 70 | 48 / 52 / 33 | 27 / 34 / 27 |
| 24 | 8 cm | 71 | 25 / 30 / 24 | – |

Launched ≤ 1%.

**Predictions (16:48):**
- L1 (within 5 points of the drum at 1.25 / 2.5 / 5 cm, 2 of 3): **held at 1.25 and 2.5 cm, failed at 5 cm** (0 of 3; 10–37 points under).
- L2 (8 cm within 10 of own 2.5 cm): **failed** (40–50 points under).
- L3 (false arrows ≤ 0.02 in the band): **2 of 3 seeds**; seed 3 reaches 0.033.
- L4 (summed control ≥ 10 under, 2 of 3): **held** at 5 cm (−37 / −28 / −12 on 16). At 1.25 cm the sum is mixed (seed 3 summed beats seed 3 averaged).

**Reading.**
- Averaging is what makes the learned spread work at all across density: the summed ribbon, schooled the same way, loses 12–37 points more at 5 cm.
- Where its cells are close (0.83–2.5 cm), the learned averaged ribbon does what the hand kernel does, in 2 of 3 seeds, with no normalisation given.
- It fails at coarse spacings, inside the trained band too. A likely cause, a design mistake of mine: the link reach is 6 cm, and the window weight at 5 cm is (1 − (5/6)²)² ≈ 0.09. A 5 cm skin barely hears its neighbours, and an 8 cm skin not at all.

**v2 (running now, same school):** REACH = 12 cm (bumps at 0 / 4 / 8 / 12 cm, width 3 cm), averaged and summed arms, 3 seeds each, `VTAG=_r12`.

**v2 predictions:**
- **L5.** At 5 cm the averaged v2 skin is within 5 points of the drum on 16 and 24, 2 of 3 seeds.
- **L6.** At 1.25 and 2.5 cm it stays within 5 points of the drum, 2 of 3.
- **L7.** At 8 cm within 10 points of its own 2.5 cm score, 2 of 3.
- **L8.** The summed control stays ≥ 10 points under at 5 cm, 2 of 3.
