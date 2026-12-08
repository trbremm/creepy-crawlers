# Tentacle touch skin (walk/tentskin.py), 2026-12-08 — summary

Held (%), 300 test touches, ES fine-tuned field-port bend cells (receivers 1 / 2 / 3). Skin = mean of 3 skin seeds laid at 2.5 cm (trained);
ring = mean of the 3 old per-segment ring senders (LOG 12:11). Raw: tskin_boards.json, tfield_boards_es_2_best.json.

| Segments | Designed field | Skin, at once | Ring, at once | Skin, late | Ring, late |
|---|---|---|---|---|---|
| 8 | 61 / 49 / 55 | 58 / 45 / 55 | – | – | – |
| 12 | 89 / 85 / 84 | 77 / 76 / 75 | – | – | – |
| 16 | 93 / 90 / 91 | 86 / 86 / 85 | 84 / 82 / 81 | 90 / 87 / 89 | 93 / 89 / 91 |
| 24 | 81 / 75 / 63 | 82 / 74 / 63 | 46 / 61 / 35 | 96 / 93 / 90 | 82 / 88 / 75 |

Untrained spacings, at once (skins 1 / 2 / 3, mean of receivers): 16 seg: 1.25 cm 84 / 39 / 64, 5 cm 75 / 45 / 79; 24 seg: 1.25 cm 61 / 27 / 52, 5 cm 49 / 25 / 63.
Controls (16): zero 0%, shuffled 12%. Skin alone (tskin_quality.json): side right 100%, peak within 10 cm 92–95% at 1.25–8 cm.
