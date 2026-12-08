## 2026-12-08 15:13 — Drum-mode touch skin: results; trained at one spacing, it keeps its score from 1.25 to 8 cm (within 4 points, 3 of 3 seeds)



Results of the plan in LOG 14:50 (`walk/tentskin_drum.py`). Cloud, 3 seeds, trained at 2.5 cm only (13 s each). Raw: `walk/results/feel/tskindrum_quality.json`, `tskindrum_boards.json`; logs in `walk/results/feel/logs/`. Weights `walk/runs/tskindrum_<s>.pt` (178 numbers each).

**Skin alone** (300 touches per spacing and seed): the side is right on 99.3–100%, and the peak is within 10 cm on 94–98% and within 5 cm on 72–86%, flat from 1.25 to 8 cm. Mean |arrow| on cells far from the touch is 0.006–0.007 at every spacing; the learned skin of LOG 14:44 gave up to 0.10. The learned skin's peak scores were 92–95% within 10 cm and 65–78% within 5 cm.

**Boards** (held, 300 touches, fine-tuned field-port bend cells; mean of the 3 drum skins, receivers 1 / 2 / 3):

| Segments | Designed field | Learned skin 2.5 cm (LOG 14:44) | Drum 1.25 cm | Drum 2.5 cm | Drum 5 cm | Drum 8 cm |
|---|---|---|---|---|---|---|
| 8 | 61 / 49 / 55 | 58 / 45 / 55 | – | 58 / 46 / 52 | – | – |
| 12 | 89 / 85 / 84 | 77 / 76 / 75 | – | 80 / 79 / 75 | – | – |
| 16 | 93 / 90 / 91 | 86 / 86 / 85 | 87 / 82 / 84 | 87 / 83 / 84 | 86 / 82 / 84 | 84 / 79 / 82 |
| 24 | 81 / 75 / 63 | 82 / 74 / 63 | 79 / 71 / 61 | 78 / 73 / 61 | 78 / 73 / 60 | 77 / 74 / 62 |

24 segments, port 0.4 s late, 2.5 cm: 95 / 92 / 90% (learned skin 96 / 93 / 90%). Launched ≤ 0.7%.

Per drum skin (mean of 3 receivers), largest change from its own 2.5 cm score across 1.25–8 cm: 16 segments 3.6 / 3.1 / 2.3 points (8 cm is always the lowest); 24 segments 2.0 / 1.0 / 1.6 points.

The learned skin at untrained spacings, for comparison (LOG 14:44, per skin): 16 segments 39–84% at 1.25 cm, 45–79% at 5 cm.

**Predictions (14:50):**
- D1 (within 5 points of own 2.5 cm score at 1.25, 5, 8 cm, 16 and 24 segments, 3 of 3): **held** (largest change 3.6).
- D2 (far arrow ≤ 0.02 at every spacing): **held** (0.006–0.007).
- D3 (at 2.5 cm within 5 points of the learned skin): **held** on 16 (+1 / −3 / −1) and 24 (−4 / −1 / −2).
- D4 (wide objects widen the spot and cost on 24 first): not separated out; 24 is 1–4 points under the learned skin, which may be this.

**Reading.**
- The owner's question answered with the eigen tool: the skin now scales. Its spreading is the heat kernel of its own chain, from the eigen decomposition of the link matrix with links in metres; the trained part is a 178-number local cell that only says "pressed, which side". Trained at one spacing, it gives the same arm scores with 128 cells or 20.
- Nothing is lost against the learned skin at its own spacing (within 4 points), the 24-segment arm still holds 90–95% late, and training takes 13 s instead of 20 minutes.
- More of it is hand-written: the spread and its normalisation (a fixed kernel set by geometry, like the port slice). The learned skin had learned that spread, but only for the spacings it saw.
- Same lesson as the seams and the twist join: let the shape do the operation, train only what the shape cannot know.

**Next:** the second half of the owner's question, the twist join (multiplication): turn each segment's arrow by where along the segment the touch is (number-to-angle part), so the finer skin reaches the bend cells as finer touch. That needs bend cells retrained to read the angle.
