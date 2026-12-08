## 2026-12-08 16:25 — Gap under the density rule: results, the stacked motion eye gets worse (port 79-84%, chance at half density)


Follows "Closing the stacked eye's motion gap, under the density rule" (design, predictions, addendum). Raw: `vision/results/glam_s*.json`,
`gmed_*.json` (first batch, stuck), `gmed_*_c.json` (curriculum). Not on the site yet.

**Curriculum medulla** (`STAGE=medulla ARM=port|hear SEED=1,5,6,7 LSEED=2 CURR=1000 SUF=_c`: 1,000 steps at density 1, then 2,000 at
density 0.5 / 1 / 2). N = 12 mixed textures; sign of motion (|v| > 0.2):

| arm | seed | density 0.5 | 1 | 2 | 3 (never trained) | at density 1: N = 6 / 32; unseen bar |
|---|---|---|---|---|---|---|
| port | 1 | 0.57 | 0.83 | 0.72 | 0.73 | 0.65 / 0.76; 0.77 |
| port | 5 | 0.53 | 0.79 | 0.88 | 0.82 | 0.85 / 0.67; 0.86 |
| port | 6 | 0.54 | 0.84 | 0.88 | 0.87 | 0.70 / 0.81; 0.92 |
| port | 7 | 0.53 | 0.80 | 0.83 | 0.84 | 0.84 / 0.78; 0.81 |
| hear | 1 | 0.54 | 0.75 | 0.79 | 0.83 | 0.72 / 0.70; 0.80 |
| hear | 5 | 0.55 | 0.73 | 0.80 | 0.84 | 0.78 / 0.69; 0.61 |
| hear | 6 | 0.55 | 0.58 | 0.81 | 0.74 | 0.63 / 0.75; 0.79 |
| hear | 7 | chance at every density | | | | |

Earlier references (summed links, density 1 only): stacked medulla 0.88 (2 of 3), motion v2 with the hand change input 0.96-0.97 (3 of 3).

**Predictions.** G1 half: the density lamina learns 3 of 3, but correlation >= 0.9 holds only at density >= 1 (0.64-0.92 at 0.5).
G2 failed: port reaches 0.79-0.84 at density 1, not >= 0.94. G3 failed the bad way: hear falls to 0.58-0.75 (and 1 of 4 dead).
G4 failed: half density is chance for every medulla; 2x and 3x hold (0.72-0.88).

**Reading.**
1. **Yes, normalization affects this, badly for motion.** Under the density rule the stacked motion eye is worse than the summed one:
   0.79-0.84 instead of 0.88, and nothing at half density. Motion needs a fine comparison between neighbouring columns in time; at half
   density each column keeps 8 random points of its 16, and that comparison is lost. The lamina (a per-column, per-tick job) survives better.
2. **Schooling at varied density from step 1 learned nothing** (0 of 7 starts, both arms). A curriculum (density 1 first) is needed.
3. **The relay port helps** under the rule too: port 4 of 4 learn, 0.79-0.84, against hear 3 of 4, 0.58-0.75.
4. **The comparison with 96% is no longer fair:** the hand-input ring was trained with summed links at one density. A fair gap needs it
   retrained under the same rule.

**Open choice for the owner:** whether half density belongs in the motion school (it breaks it), and whether to retrain the reference.
