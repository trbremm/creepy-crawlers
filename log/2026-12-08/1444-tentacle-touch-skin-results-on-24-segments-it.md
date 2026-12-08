## 2026-12-08 14:44 — Tentacle touch skin: results; on 24 segments it matches the designed field (old senders 35-61%), late 90-96%; untrained densities fail



Results of the plan in LOG 13:56 (`walk/tentskin.py`). Cloud (not FP-WORKSTN-007), 3 processes. Skins: 3 seeds, 2,500 steps each, about 20 min (`runs/tskin_<s>.pt`, `results/feel/tskin_train_<s>.json`). Raw: `results/feel/tskin_quality.json`, `results/feel/tskin_boards.json`; logs in `results/feel/logs/`. Old ring-sender numbers from `tfield_boards_es_2_best.json` (LOG 12:11), same touches, same receivers.

**A bug first.** The first boards held 0% everywhere, the designed field included. `tentskin.py` imported `tentacle.py` before `tentfeel.py`, and `tentfeel.py` is what sets the muscle settings (MUSCTH 2.4, MUSCG 3.0) that `tentacle.py` reads when imported. Fixed by importing `tentfeel` first; the broken run is kept as `tskin_boards_bug_importorder.json`. The skins themselves were not affected (they use only the arm's length and radii).

**Skin alone** (300 touches per spacing and seed, seeds 1 / 2 / 3). The side is right on 100% of touches at every spacing (98.7% for seed 2 at 8 cm). The arrow's peak is within 10 cm of the touch on 92–95%, and within 5 cm on 65–78%, and these numbers are flat from 1.25 cm to 8 cm spacing (128 down to 20 cells). Field error (MSE) is 0.004–0.005 at trained spacings, 0.005–0.015 at 1.25 cm.

**Boards** (held, 300 touches; receivers 1 / 2 / 3; skin = mean of the 3 skins at 2.5 cm; ring = mean of the 3 old per-segment ring senders):

| Segments | Designed field | Skin, at once | Ring senders, at once | Skin, 0.4 s late | Ring senders, late |
|---|---|---|---|---|---|
| 8 | 61 / 49 / 55 | 58 / 45 / 55 | – | – | – |
| 12 | 89 / 85 / 84 | 77 / 76 / 75 | – | – | – |
| 16 | 93 / 90 / 91 | **86 / 86 / 85** | 84 / 82 / 81 | 90 / 87 / 89 | 93 / 89 / 91 |
| 24 | 81 / 75 / 63 | **82 / 74 / 63** | 46 / 61 / 35 | **96 / 93 / 90** | 82 / 88 / 75 |

Per skin, at once: 16 segments 83–88%, 24 segments 62–83%; the 3 skins are within 5 points of each other for every receiver. Controls on 16: zero field 0%; the skin's field from another touch 12%. Launched ≤ 1.7%.

**Density** (skin laid at a spacing it never trained on; held at once; skins 1 / 2 / 3, mean of the 3 receivers):

| Segments | 1.25 cm (128 cells) | 2.5 cm (trained) | 5 cm (32 cells) |
|---|---|---|---|
| 16 | 84 / 39 / 64 | 87 / 86 / 84 | 75 / 45 / 79 |
| 24 | 61 / 27 / 52 | 74 / 72 / 72 | 49 / 25 / 63 |

The peak stays in place, so the loss is elsewhere: at untrained spacings the skin writes small phantom touches along the rest of the arm. On 16 segments, the mean |arrow| on segments far from the touch is 0.01 at 2.5 cm, but 0.10 for skin 2 at 1.25 cm (up to 0.19 on single segments) and 0.03 at 5 cm. The bend cells curl at those phantoms.

**Predictions (13:56):**
- K1 (peak within 10 cm ≥ 95%, side ≥ 97%, every seed): **failed narrowly** on the peak (92–95%); side held (100%).
- K2 (16 at once within 4 points of the designed field, 2 of 3 receivers): **failed**, 0 of 3 (−7, −4.4, −6.6). The gain over the ring senders is +2 / +4 / +4, not the ≥ 5 predicted.
- K3 (24 at once within 10 points of the designed field for every receiver; ≥ 15 above the ring senders in 2 of 3): **held**. Within 1 point for all three; +36 / +12 / +29.
- K4 (8 and 12 within 5 points of the designed field, every receiver): **held on 8** (−3 / −4 / 0), **failed on 12** (−12 / −8 / −9).
- K5 (untrained density within 5 points on 16, 2 of 3 skins): **failed**, 1 of 3 at 1.25 cm (skin 1) and 0 of 3 at 5 cm.
- K6 (zero ≤ 1%, shuffled ≤ 15%): **held** (0%, 12%).

**Reading.**
- **One skin now serves every arm size.** The skin knows nothing of the muscle segments, and the segments read it by place. On 24 segments, where no touch part had been trained, the skin gives the bend cells exactly what the designed field gives them (82 / 74 / 63 against 81 / 75 / 63). The old per-segment senders lost 20–40 points there. With the port 0.4 s late the 24-segment arm holds 90–96%, the best 24-segment score so far (old best 75–88%). 3 skins × 3 receivers, 300 touches each.
- **On 16 segments the skin helps only a little** (+2 to +4 points at once). The old 16-segment touch school was trained on that arm, so there was less to gain; a gap of 4–7 points to the designed field remains.
- **The bend cell is now the limit.** On 24 segments the skin reaches the designed field; going higher needs a better receiver, not a finer skin. The finer touch does not reach the muscles as finer touch yet: each segment reads one interpolated value at its centre.
- **12 segments is the odd one** (8–12 points below the designed field, where 8, 16 and 24 are within 0–7). Not explained yet. The interpolation between cells 2.5 cm apart onto 13.3 cm segments is no different in kind from 16 or 24.
- **Density does not carry over on the arm**, although it does for the skin's peak. Training on 3 spacings with the spacing as an input placed the peak right at every spacing but left small false touches elsewhere at spacings it did not see, and the bend cells react to them. One of 3 skins (seed 1) is nearly unaffected at 1.25 cm. This is the same "the seed picks the solution" pattern as key finding 10. The eye ring generalised over unit counts; this skin does not yet over spacing.

**Next (options):** train the skin over a wider band of spacings (1.25–5 cm) with a penalty on phantom output away from the touch, then repeat the density boards; give the bend cell two port readings per segment (upper and lower end) so the finer skin can tell it where along the segment the touch is; look at 12 segments.
