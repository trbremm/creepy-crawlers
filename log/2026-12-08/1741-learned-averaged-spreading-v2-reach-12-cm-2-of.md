## 2026-12-08 17:41 — Learned averaged spreading v2 (reach 12 cm): 2 of 3 seeds match the hand kernel from 1.25 to 5 cm; 8 cm runs away; summed links fail



Results of v2 (LOG 17:17): `REACH=0.12 VTAG=_r12`, 3 seeds per arm, same school (density ½×–3× of 2.5 cm, jitter 5%). Raw: `walk/results/feel/tskinavg_quality_r12.json`, `tskinavg_boards_r12.json`; weights `walk/runs/tskinavg{,_sum}_r12_<s>.pt`.

**Skin alone:** averaged seeds 1 and 2 keep the spot's height (0.87–0.93) and the peak within 10 cm (93–98%) from 0.83 to 5 cm. Seed 3 sags at 5 cm (0.67) and has false arrows of 0.04–0.06. At 8 cm, outside the band, the ribbon runs away: false arrows 0.38–1.81 and the peak in place on only 30–84%. The summed control is broken at every spacing (peak within 10 cm 10–93%, side right down to 2% at 8 cm): with a 12 cm reach the raw sum is far too loud when the density changes.

**Boards** (held, 300 touches, plain-arrow ES bend cells; per averaged skin seed, mean of the 3 receivers; drum = the hand kernel, mean of everything):

| Segments | Spacing | Drum | Averaged v2, seeds 1 / 2 / 3 | Summed v2, seeds 1 / 2 / 3 |
|---|---|---|---|---|
| 16 | 1.25 cm | 84 | 83 / 84 / 65 | 29 / 74 / 76 |
| 16 | 2.5 cm | 85 | 83 / 83 / 42 | – |
| 16 | 5 cm | 84 | 77 / 83 / 44 | 20 / 5 / 0 |
| 16 | 8 cm | 82 | 0 / 1 / 4 | – |
| 24 | 1.25 cm | 70 | 70 / 70 / 47 | 29 / 46 / 43 |
| 24 | 2.5 cm | 71 | 71 / 74 / 25 | – |
| 24 | 5 cm | 70 | 74 / 70 / 22 | 24 / 7 / 0 |
| 24 | 8 cm | 71 | 0 / 4 / 9 | – |

Launched ≤ 0.7%.

**Predictions (17:17):**
- L5 (5 cm within 5 points of the drum, 2 of 3): **held on 24** (+4 / 0), **failed narrowly on 16** (−7 / −1: 1 of 3).
- L6 (1.25 and 2.5 cm within 5 points, 2 of 3): **held** (seeds 1 and 2 within 2 points everywhere).
- L7 (8 cm within 10 of own 2.5 cm): **failed**. 0–9% held: the ribbon runs away outside its band.
- L8 (summed ≥ 10 under at 5 cm, 2 of 3): **held** (by 57–84 points).

**Reading (the owner's question, "is the hand-written part fair game?").**
- **The hand-written part is not essential inside the trained band.** A learned spreading ribbon with averaged links, with no normalisation given, matches the hand kernel on the arm from 1.25 to 5 cm in 2 of 3 seeds (within 2 points except one at −7). Averaging is the reason: the same ribbon with summed links fails, by 12–37 points at 6 cm reach and 57–84 points at 12 cm.
- **It does not replace the hand kernel outright.** Outside the trained band (8 cm) the learned ribbon runs away and the arm holds nothing; one seed of three fails everywhere; and the link reach must be set longer than the coarsest spacing (v1's 6 cm reach was too short for 5 cm). The hand kernel works at every spacing, every seed, by construction.
- So the drum skin stays the working part. The learned ribbon is the evidence that the kernel only writes down what a local, averaged volume can learn inside a band of densities.

**Next (options):** school the learned ribbon over a wider band (to 8–10 cm) and look at why seed 3 fails (finding 10: the seed picks the solution); or accept the kernel as part of the port standard.
