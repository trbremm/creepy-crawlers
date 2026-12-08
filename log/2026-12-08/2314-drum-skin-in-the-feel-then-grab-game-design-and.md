## 2026-12-08 23:14 — Drum skin in the feel-then-grab game: design and predictions


Owner's pick (via the coordinator, 23:10): put the drum touch skin (PR 44, LOG 15:13) into the tentacle page's **feel-then-grab** game, as PR 45 (LOG 15:27) did for arms from holes. Keep the old touch school selectable, check parity with Python, compare the grab rate.

**Design.**
- Page: a new Touch choice in the feel-then-grab game: drum skin at 2.5 cm (default), 1.25, 5 cm, or the old touch school. With the drum skin the press reads the drum skin's own pressure points (4 per side per skin cell) each 0.02 s; its field is shown live as rust dots; at the end of the press the field per segment goes to the same field bend cell (`tfield_bend_1_es_2_best`). Join: at once or 0.4 s late. The old touch school keeps its joins (field port, two-number port, glue).
- Python: the boards in `tentskin_drum.py` ran "late" only on 24 segments. New mode `boards16late` (16 segments, skins 1-3 at 1.25/2.5/5 cm, receivers 1-3, port 0.4 s late) -> `results/feel/tskindrum_boards16late.json`. Same 300 touches (`C.touches(16, 300, 77_716)`) as the old school's boards (`tfield_boards_es_2_best.json`).
- JS: a Node check of the page's game code on those 300 touches: drum skin at once / late against Python touch by touch.

**Comparison already on file (Python, 300 touches, 16 segments, field bend cell 1):** old touch school 1/2/3 + field port: at once 84 / 85 / 82%, late 94 / 93 / 93%. Drum skins 1/2/3 at 2.5 cm at once: 88 / 87 / 86%. Designed (true) field 93%.

**Predictions.**
- P1: JS drum skin at once matches Python 88.0% with the same verdict on >= 297/300 (PR 45 got 300/300 with the same functions; here the skin is read by the game's own press, so the only difference is the press's noise).
- P2: drum late on 16 segments, receiver 1: 92-95% (same as the old school late, near the true field 93%), all 3 skins.
- P3: at once the drum skin beats the old school by 2-5 points (88 vs 82-85) on all 3 receivers.
