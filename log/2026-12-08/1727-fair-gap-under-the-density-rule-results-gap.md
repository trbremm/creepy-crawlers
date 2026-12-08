## 2026-12-08 17:27 — Fair gap under the density rule: results, gap nearly closed at 2-3x density


Follows "Fair gap under the density rule (owner: train at 1x-3x only): design and predictions" (16:48). Raw:
`vision/results/gref_s{1,2,3}.json`, `vision/results/gmed_port_s{1,5,6,7}_c13.json` (weights in `vision/runs/`, same names).
`vision/gap.py` gains `STAGE=ref` (one ring fed brightness + hand change 4 db, density-averaged, same curriculum and tests).

**Runs.** `STAGE=ref MS=1,2,3 CURR=1000 SEED=1,2,3`; `STAGE=medulla ARM=port MS=1,2,3 CURR=1000 LSEED=2 SEED=1,5,6,7 SUF=_c13`.
3,000 steps each, cloud CPU. Tests with jitter. Sign of motion (|v| > 0.2), N = 12 mixed textures:

| eye | seed | density 0.5 (untrained) | 1 | 2 | 3 | at density 1: N = 6 / 32; unseen bar |
|---|---|---|---|---|---|---|
| ref (hand input) | 1 | 0.55 | 0.93 | 0.97 | 0.96 | 0.93 / 0.94; 0.96 |
| ref | 2 | 0.67 | 0.91 | 0.93 | 0.94 | 0.92 / 0.91; 0.94 |
| ref | 3 | 0.56 | 0.88 | 0.93 | 0.89 | 0.91 / 0.87; 0.94 |
| stack (lamina -> medulla, relay) | 1 | 0.60 | 0.88 | 0.94 | 0.93 | 0.91 / 0.89; 0.93 |
| stack | 5 | 0.55 | 0.84 | 0.95 | 0.93 | 0.90 / 0.85; 0.92 |
| stack | 6 | 0.55 | 0.75 | 0.92 | 0.93 | 0.81 / 0.89; 0.92 |
| stack | 7 | 0.51 | 0.87 | 0.89 | 0.92 | 0.87 / 0.84; 0.94 |

Correlation with the true speed: ref 0.84-0.89, stack 0.75-0.83 (density 1, N = 12).
Means: density 1 ref 0.91, stack 0.84 (gap 7 points; median stack 0.86, gap 5); density 2 ref 0.94, stack 0.93 (gap 2);
density 3 ref 0.93, stack 0.93 (gap 0).

**Against predictions.**
- H1 held, roughly: ref learns 3 of 3; 0.88-0.93 at density 1 (predicted 0.90-0.95), below its summed version's 0.96.
- H2 half: dropping half density helps 3 of 4 stack seeds at density 1 (0.84-0.88 vs 0.79-0.84 before) and all 4 at density 2
  (0.89-0.95 vs 0.72-0.88). Seed 6 got worse at density 1 (0.75, was 0.84).
- H3 held at the top edge: 7 points on the mean, 5 on the median, at density 1. At 2x and 3x the gap is 0-2 points.
- H4 held: half density is near chance for both (ref 0.55-0.67, stack 0.51-0.60).

**Reading.**
1. The density rule costs the hand-input ring too (0.96 -> 0.91), so most of the old 8-point gap at density 1 was the rule, not the stack.
2. With more points per column (2x, 3x) the learned stack matches the hand input: the comparison between neighbouring columns needs
   enough points; at 1x it is noisy, at 0.5x it is gone.
3. Half density is a known limit for motion parts (both eyes), listed on the datasheets.
4. Stack seed 6 is the weak one (0.75 at 1x, fine at 2-3x); 4 of 4 seeds learn.

**Next.** Site section 6, journal, PARTS.md datasheets (lamina, medulla, ref). Then plan step 3 (chiasm) or the relay ribbon.
