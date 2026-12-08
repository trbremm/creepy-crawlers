## 2026-12-08 23:35 — Mini school: bend cell fine-tuned on the drum skin's field, design and predictions


Owner (22:32, via the coordinator): workers pick their own next step, merge their own PRs when results hold on fresh tests, think in mini skill schools that compound on shelf parts. PR 51 merged (LOG 23:21 result: a port with Python parity). This is the next step named there.

**Why.** In feel-then-grab the drum skin beats the old touch school with the port on at once (88 vs 83%) but loses late (90 vs 92%), and late helps it only 2-5 points (old: 8-11). The field bend cells were ES fine-tuned on the designed field from the true touch, never on the drum skin's field.

**School** (`walk/tentdrum_es.py`): the same ES as `tentfield_es.py` ETAG _2 (sigma 0.005, pop 12 antithetic, 12 touches per size, 30 generations, best kept on a fixed check set of 60 touches), starting from `tfield_bend_<s>_es_2_best`, seeds 1-3. Port on at once, fed the drum skin's field: skin seed drawn 1-3 and spacing log-uniform 1.25-5 cm per touch (density rule), the skin's own press noise. Sizes 12 and 16. Shelf parts frozen: drum skins 1-3, port slice.

**Tests** (fresh: the 300 board touches, never used in ES): 12/16/24 segments, drum skins 1-3, at once and 0.4 s late; 16 also at 1.25 / 5 / 8 cm. Compared with the old cells on the drum skin (`tskindrum_boards.json`, `tskindrum_boards16late.json`) and the old touch school (`tfield_boards_es_2_best.json`).

**Predictions.**
- Q1: 16 at once, 2.5 cm: up 2-5 points (receivers 1/2/3 were 87/83/84 mean of skins), 3 of 3 seeds.
- Q2: 16 late: still below at-once + 3; the late gap to the old school (92-94) does not close (I expect the gap comes from the drum spot's shape, not the cell).
- Q3: spacing 1.25-8 cm on 16 stays within 4 points of 2.5 cm (trained 1.25-5; 8 cm is outside).
- Q4: 24 segments at once (untrained size) does not drop by more than 3 points (it was 78/73/61).
- Merge rule: merge if Q1 holds on >= 2 of 3 seeds and nothing else drops by > 3 points; else log as a failure and keep the old cells on the page.
