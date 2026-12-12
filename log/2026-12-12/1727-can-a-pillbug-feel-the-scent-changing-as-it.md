## 2026-12-12 17:27 — Can a pillbug feel the scent changing as it rolls

Base f4a3c2fe. In smooth seed 12 the roll desire falls to .51 at 3 s when scent is .61. The body opens with a long crawl left. In the .85 gap seed 12 scent falls .27 to .22 while going around a stone. Does sensing progress help choose a gait? Frozen glam_s3 from the earlier replay, complementary scalar inputs every .5 s. A handwritten join adds .65 times the signed reading times 4p(1-p) to existing roll desire p. No new direction, position or obstacle inputs. Keep reflexes. Predict later opening on smooth approaches, less time and lower expenditure. A retreat from a gap might look like failure even on the right path. Compare ordinary, silent, reversed and exact differences. Pilot seed 12 on smooth, mixed, narrow and hillside, then different grounds and boards. Record paid energy through arrival, not reserve after recharge. Controls on fresh trials decide whether to promote.

Seed 12 with board 1. Off, eye, reversed, exact arrival seconds on smooth were 6.20, 5.30, 7.08, 4.98. On mixed 11.34, 10.68, 11.60, 10.46. On .85 gap 8.84, 7.84, 10.34, 7.54 with contact counts 33, 44, 66, 26. Hillside reversed was fastest at 19.50 vs 21.64 off and 21.84 eye. Freeze the join. Run fixtures 37, 83, 149 across boards 1-3 on these four terrains plus stones and gravel. Score time with 40 s cutoff and charge spent. Do not equate faster with fewer contacts.

[Fresh cases](../../pillbug/results/pillbug-scent-2026-12-12.jsonl) across 3 boards by 3 fixtures per terrain. Mean seconds include timeouts. Cost is a fraction of a full reserve, excluding recharge.

| Ground | Original s | Eye s | Reverse s | Difference s | Original cost | Eye cost |
| --- | --- | --- | --- | --- | --- | --- |
| Smooth | 6.200 | 5.293 | 7.102 | 5.002 | .289 | .276 |
| Crossing | 11.482 | 10.767 | 11.762 | 10.573 | .406 | .395 |
| Narrow | 12.673 | 8.224 | 10.227 | 7.798 | .340 | .355 |
| Hillside | 17.362 | 16.749 | 17.569 | 16.653 | .502 | .501 |
| Stones | 18.222 | 17.813 | 18.816 | 17.413 | .516 | .508 |
| Gravel | 17.751 | 17.751 | 17.751 | 17.751 | .436 | .436 |

Only the original missed one shelter. Fixture 149 board 3 remained in the gap at 40 s, while the eye escaped in 8.36 s. Reverse also escaped in 10.86 s, so the escape alone cannot establish that sign mattered. Direct subtraction was fastest on every terrain that changed. Keep this optional. Look under Hot and cold, try Sticking point at .85 diameters. Run node pillbug/scent-probe.mjs --fresh --raw. Export with python -B vision/export_lamina.py and rebuild with python pillbug/build.py --offline. The browser checks a frozen full-ring replay before starting. The join changes the desire to roll only. Existing receptors still supply direction.
