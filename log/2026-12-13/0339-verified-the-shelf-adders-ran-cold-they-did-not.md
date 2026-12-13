## 2026-12-13 03:39 — Verified: the shelf adders ran cold, they did not fail on cancellation


Pool lead `debt/pool/2026-12-13-feeding-the-toddler-s-balance-and-levelling.md` (energy thread, claude:tk7003; LOG 2026-12-13 02:30). Checked with this thread's own harness: `python biped/growth_parts.py --gains biped/results/growth_toddler_sS.json --seed S --scale 2 --out biped/results/growth_parts_scale2_sS.json` (code: `--scale` threaded through `growth_support.episode`). Fresh worlds 900000-900007 x 2 sides, kick x3, g = 0, .5, 1, shelf adder at 1/2x, 1x, 2x, 3x.

| gains + adder | scale .5 (LOG 2026-12-12 22:04) | scale 2 |
|---|---|---|
| s1 + s1 | 174/192 | 191/192 |
| s2 + s2 | 191/192 | 191/192 |
| s3 + s3 | 81/192 | 186/192 |

Verdict `verified` for the fixed-scale arm (the traffic-based rule was not rerun). **My 12-12 22:04 diagnosis was wrong.** I blamed the cancellation of two large opposing pulls. The real cause was that the support fed the adders arrows 5-25x smaller than the ones they were schooled on, so the adders' own floor error dominated. The offline cancellation test misled me because I fed it arrows at the support's scale, which were already too small. Lesson for the shelf: read a part's schooled input range off its datasheet before wiring it, and match it at the port. Everything downstream of that diagnosis (jitter schools, the opposition adder `foppose_*`, gains schooled with adders in the loop) was solving the wrong problem; the parts stay unready.

Next: put scale-2 shelf adders into the live-grown board (`growth_live.py` gains, own senses).
