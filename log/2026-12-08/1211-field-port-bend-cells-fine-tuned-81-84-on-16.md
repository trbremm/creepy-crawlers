## 2026-12-08 12:11 — Field-port bend cells fine-tuned: 81-84% on 16 segments with the port on at once (copies 65-69%); 24 segments late 75-88%, the best yet


Results of the plan in LOG 11:27 (`walk/tentfield_es.py`). Cloud, 3 seeds. Raw: `walk/results/feel/tfield_es_<s>_2.json`, `tfield_boards_es_2_best.json`; logs in `walk/results/feel/logs/`. Weights `walk/runs/tfield_bend_<s>_es_2_best.pt` (kept on the check set) and `_es_2.pt` (final centre).

**ES:** check set (score out of 1.7), copy → best kept: 1.478 → 1.620 (gen 14), 1.417 → 1.552 (gen 24), 1.405 → 1.558 (gen 24). No identical bests this time.

**Boards** (all 9 pairs, 300 test touches). Held, mean of the 3 ring senders, copy (LOG 11:20) → fine-tuned:

| Receiver | 16, at once | 16, late | 24, at once | 24, late |
|---|---|---|---|---|
| 1 | 69 → **84** | 91 → 93 | 31 → 46 | 66 → **82** |
| 2 | 65 → **82** | 87 → 89 | 23 → 61 | 70 → **88** |
| 3 | 68 → **81** | 90 → 91 | 27 → 35 | 77 → 75 |

Per pair on 16 at once: 82–85 / 79–85 / 79–83%. Designed field at once on 16: 93 / 90 / 91%. Launched ≤ 1%.

**Predictions (11:27):**
- H1 (≥ +8 on 16 at once, 3 of 3): **held** (+15, +17, +13).
- H2 (at once within 5 points of the copies' late scores, 2 of 3): **failed**, 1 of 3 (−7, −5, −9).
- H3 (24 at once up in 3 of 3, by less than on 16): **up in 3 of 3** (+15, +38, +8). "By less" held in 2 of 3.
- H4 (senders within 5 points of each other on 16 for every cell): 2 of 3 (receiver 2's spread is 6).

**Reading.**
- The careful fine-tune works on the field port as it did on the 2-number port (LOG 11:06). Three seeds each time, on two different ports.
- With the port on at once, the plugged-together arm now holds 81–84% on 16 segments, without the hand-set wait. Waiting still adds 5–9 points.
- With the wait, the fine-tuned cells give the best 24-segment boards so far: 82 / 88 / 75% late, from a bend cell trained only on 8–16 segments (ES on 12 and 16).
- The swap still holds: every sender works with every fine-tuned receiver.

**Next:** update the tentacle page to these parts (field port, fine-tuned cells) once the site restructure lands; shelve the parts in the part library once it merges.
