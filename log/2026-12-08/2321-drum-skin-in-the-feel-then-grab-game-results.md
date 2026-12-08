## 2026-12-08 23:21 — Drum skin in the feel-then-grab game: results


Results of the plan in LOG 23:14. Cloud (4 cores), not Roland: the runs were small (Python 9 jobs × 900 grabs, about 6 minutes; Node 8 × 300 grabs, under a minute each).

**Code.**
- `walk/tentskin_drum.py`: new mode `boards16late` (16 segments, port 0.4 s late; the boards ran late only on 24). -> `results/feel/tskindrum_boards16late.json`, log `results/feel/logs/tskindrum_boards16late.log`.
- `docs/tentacle/index.html` (= `walk/tentacle_toy/web/index.html`): feel-then-grab gets a Skin row (drum skin 2.5 cm default, 1.25, 5 cm, old touch cells). With the drum skin the press reads the skin's own points each 0.02 s and shows them and the field live; at the end the field per segment goes to the field bend cell (`tfield_bend_1_es_2_best`, unchanged), at once or 0.4 s late. Join offers only the field port for the drum skin. Stats are kept per skin and join. Checked headless in Chromium: no console errors, 31 of 33 held in one fast session.
- `walk/tentacle_toy/feeldrum.mjs` (new): the game's steps, with `makeFeel` taken from the page itself, on the 300 board touches, touch by touch against Python. `feel_ref/drum_depths.py` (new): the press depths Python draws per spacing (its rng also feeds skin noise, so they differ by spacing; using the 2.5 cm depths at 1.25 cm gave only 283/300 same verdicts, which was this, not a bug).
- Output: `walk/tentacle_toy/feel_ref/feeldrum_out.txt`, per-touch lists in `walk/results/feel/feeldrum/`.

**Page code against Python** (field bend cell 1, skin 1, 300 touches):

| | JS held | Python held | same verdict |
|---|---|---|---|
| drum 2.5 cm, at once | 88.0% | 88.0% | 298 |
| drum 1.25 cm, at once | 87.0% | 87.0% | 300 |
| drum 5 cm, at once | 86.7% | 86.0% | 298 |
| drum 2.5 cm, late | 90.0% | 90.3% | 299 |
| drum 1.25 cm, late | 90.7% | 90.7% | 300 |
| drum 5 cm, late | 91.3% | 91.3% | 300 |
| old touch cells, at once | 82.7% | (school seeds 84 / 85 / 82) | – |
| old touch cells, late | 92.3% | (93.7 / 93.3 / 93.0) | – |

Side right 100% and segment within one 100% for every sense on these touches. (The game's drum skin has no noise; Python adds 0.2 mm to pressed points, hence the 2 differing verdicts.)

**Python, all 3 drum skins × 3 receivers** (held %, skins 1 / 2 / 3; old school seeds 1 / 2 / 3 from `tfield_boards_es_2_best.json`):

| Receiver | old at once | drum at once 1.25 / 2.5 / 5 cm | old late | drum late 1.25 / 2.5 / 5 cm |
|---|---|---|---|---|
| 1 | 84 / 85 / 82 | 87 86 87 / 88 87 86 / 86 86 87 | 94 / 93 / 93 | 91 89 91 / 90 89 90 / 91 91 90 |
| 2 | 82 / 85 / 79 | 83 81 82 / 83 82 83 / 84 79 82 | 92 / 90 / 86 | 88 87 89 / 89 88 88 / 88 86 86 |
| 3 | 83 / 81 / 79 | 85 84 84 / 85 83 84 / 85 85 84 | 91 / 91 / 90 | 89 89 89 / 88 88 88 / 88 87 85 |

**Predictions (23:14):**
- P1 (JS = Python at once, >= 297/300 same): **held** (298-300 at every spacing, at once and late).
- P2 (drum late 92-95% on receiver 1): **failed**: 89-91%. Late lifts the drum skin only 2-5 points; it lifts the old school 8-11.
- P3 (drum beats old at once by 2-5 points, all receivers): **held on receivers 1 and 3** (+2 to +6), **mixed on 2** (drum 79-84 vs old 79-85).

**Reading.**
- The drum skin is the better sense when the grab starts at once (the page's default), and it scales to other spacings; the old touch cells are better when the bend cell waits 0.4 s. Neither is retrained here.
- Why waiting helps less: not tested. A guess: the drum field's spot always has height 1 and is sure from the first tick, so waiting adds little; the old school's field is weaker and less sure, and the 0.4 s lets the arm settle first. The receivers were fine-tuned on the old school's field (ES), not the drum's. Fine-tuning a receiver on the drum field would test it.
- Single-touch-set numbers: one set of 300 touches, 3 × 3 seeds in Python, 1 × 1 in the page.

**Next:** offer the owner an ES fine-tune of the field bend cell on the drum field (16 segments, late and at once).
