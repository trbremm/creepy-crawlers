## 2026-12-08 16:29 — Twist join on the tentacle: results; the cells use the angle but hold less (fails); the ES fine-tune barely took



Results of the plan in LOG 15:17 (`walk/tenttwist.py`). Cloud, 3 seeds. Raw: `walk/results/feel/ttwist_bend_<s>.json`, `ttwist_es_<s>.json`, `ttwist_boards.json`; logs in `walk/results/feel/logs/`. Weights `walk/runs/ttwist_bend_<s>{,_es,_es_best}.pt`.

**Copy (DAgger, 8 iterations, about 8 min):** quick check (40 touches) at the end 50–70% on 8, 75–80% on 12, 80–83% on 16. The old copies (LOG 11:20) ended at 55–65 / 78–88 / 70–85%: the same range.

**ES (same settings as LOG 11:24, 30 generations, about 35 min):** check score, copy → best kept: 1.433 → 1.433 (no gain; the copy is kept), 1.377 → 1.462 (gen 29), 1.473 → 1.490 (gen 24). The old cells gained +0.14 / +0.14 / +0.15.

**Boards** (held, 300 touches, port at once unless said; receivers 1 / 2 / 3; drum = mean of the 3 drum skins):

| Segments | Old ES cells, designed | Old ES cells, drum 2.5 cm | Twist copies, designed turned | Twist ES, designed turned | Twist ES, drum turned 2.5 cm | Twist ES, arrow not turned (designed) |
|---|---|---|---|---|---|---|
| 8 | 61 / 49 / 55 | 58 / 46 / 52 | 52 / 61 / 58 | 52 / 56 / 59 | 54 / 54 / 55 | 60 / 65 / 51 |
| 12 | 89 / 85 / 84 | 80 / 79 / 75 | 80 / 81 / 79 | 80 / 82 / 80 | 75 / 76 / 75 | 40 / 73 / 16 |
| 16 | 93 / 90 / 91 | 87 / 83 / 84 | 74 / 78 / 79 | 74 / 81 / 81 | 71 / 78 / 76 | 21 / 79 / 0 |
| 24 | 81 / 75 / 63 | 78 / 73 / 61 | 61 / 44 / 7 | 61 / 51 / 2 | 58 / 53 / 2 | 14 / 51 / 0 |

Drum turned arrow at other spacings (twist ES): 16 segments 72 / 79 / 76 (1.25 cm), 72 / 77 / 75 (5 cm); 24 segments 57 / 52 / 2 and 57 / 55 / 2. Drum with φ = 0: 16: 21 / 73 / 0; 24: 15 / 49 / 0. 24 segments, drum turned, port late: 87 / 91 / 3 (old cells with the drum skin: 95 / 92 / 90). Launched ≤ 1%.

**Predictions (15:17):**
- T1 (24 at once, twist ES beats old ES by ≥ 5 in 2 of 3): **failed**. 20, 24 and 61 points below.
- T2 (16 at once within 2 points or better, 3 of 3): **failed**. 19, 9 and 10 points below.
- T3 (drum turned arrow within 6 points of the designed one; spacings within 5): **held** (16: −3 / −3 / −5; 24: −3 / +2 / 0; spacings within 3).
- T4 (unturned arrows cost ≥ 10 on 24 in 2 of 3): **held**. Receivers 1 and 3 drop to 0–21% everywhere from 12 segments up; receiver 2 barely uses the angle.

**Reading.**
- **The twist join fails here.** The cells do read the angle (take it away and two of three collapse), but the arm holds less than with the plain arrow, at every size from 12 up. Receiver 3 holds 2–7% on 24 segments.
- **The loss is in the fine-tune, not the copy.** Copied, the twist cells hold about what the old copies did (16 segments 74–79% against 72–81% for the old copies with the designed field; 24 segments 7–61% against 37–56%). The old cells then gained 12–18 points on 16 from the careful ES; the twist cells gained 0–3. One seed's ES never beat its starting point.
- **Why, a guess (not tested):** with the angle, the copied cell leans on a second input that the teacher's rule does not need (the rule only needs where the touched segment ends, which the arrow lengths along the chain already say). That may make it more brittle and its ES landscape flatter. Receiver 3 relies on the angle completely at 24 segments, where the angle differences between neighbours are new.
- **The drum skin's part works:** its turned arrow is as good as the designed one and keeps it across spacings. The failure is the receiver's.
- The plain arrow with the drum skin (LOG 15:13) stays the working tentacle.

**Next (options, not started):** ES with more generations or a larger σ for the twist cells; or keep the plain arrow and give the angle only to the segment that is touched; or drop the twist for the tentacle and use it where a product is really needed.
