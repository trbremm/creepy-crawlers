## 2026-12-09 00:36 — Bend cell fine-tuned on the drum skin's field: results, a failure


Results of the plan in LOG 2026-12-08 23:4x (`walk/tentdrum_es.py`). Cloud.

**Run.** First try with the ES step of `tentfield_es.py` (ESLR 0.01): the check score fell at once (seed 1: 1.47 -> 1.13 by generation 4, never back; seed 2 likewise), so both were stopped; logs kept in `results/feel/logs/tdrum_v1_lr01/`. A cell that is already fine-tuned needs a smaller step. Second try ESLR 0.002, 30 generations, 3 seeds (about 8 min each at 4 processes): check (60 touches) 1.467 -> 1.587 (best gen 29), 1.518 -> 1.587 (gen 9), 1.485 -> 1.518 (gen 4). Logs `results/feel/logs/tdrum_es_<s>.log`, `results/feel/tdrum_es_<s>.json`.

**Fresh tests** (300 board touches per size, never used in ES; mean over drum skins 1-3 and, on 16, spacings 1.25/2.5/5 cm; `results/feel/tdrum_boards.json`, summary `tdrum_boards_summary.txt`):

| size, cell | at once new / old | late new / old |
|---|---|---|
| 16, 1 | 87.9 / 86.7 (+1.2) | 89.5 / 90.3 (-0.9) |
| 16, 2 | 83.9 / 82.1 (+1.8) | 92.3 / 87.7 (+4.6) |
| 16, 3 | 84.3 / 84.2 (+0.1) | 90.3 / 87.9 (+2.4) |
| 24, 1 | 77.2 / 78.4 (-1.2) | 85.2 / 95.1 (-9.9) |
| 24, 2 | 61.7 / 73.0 (-11.3) | 90.8 / 92.2 (-1.4) |
| 24, 3 | 59.4 / 61.2 (-1.8) | 89.7 / 90.3 (-0.7) |

**Predictions:** Q1 (16 at once +2-5 on >= 2 of 3) **failed** (+0.1 to +1.8). Q2 (late gap does not close) **mixed**: 2 of 3 cells gain 2-5 points late on 16. Q3 (spacing) held (within 3 points across 1.25-5 cm). Q4 (24 not worse than -3) **failed**: cell 2 at once -11, cell 1 late -10.

**Reading.** Fine-tuning on the drum field buys almost nothing on the trained size and costs on the untrained one; the shelf cells stay. The drum skin's late gap (LOG 23:21) is not mainly the cell's. Merge rule from the design: failure, not used on the page.
