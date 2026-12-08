## 2026-12-08 15:17 — Twist join on the tentacle: each segment's arrow turned by where the touch sits along it; design and predictions



**Owner** ("yes", 15:16, to "merge PR 44, and start the twist join so each segment feels where along it the prey is").

**Idea.** The field-port arrow per segment has been (side × spot, 0). Its length says how close the touch is, its sign the side, and its second direction was unused. The twist join of the multiplier work (LOG 14:20 / 14:39: multiply by a turn) turns it by where the touch sits relative to the segment's centre. The segment can then tell "just below my centre" from "just above", and not only "near".

**Design (`walk/tenttwist.py`, new):**
- **Turned arrow:** m_k = side · g_k · (cos φ_k, sin φ_k), φ_k = 60° · clip((z_touch − z_k) / 0.1 m, −1, 1). φ stays within ±60°, so the side (the sign of the first direction) is never lost.
- **Sender:** the drum skin (LOG 15:13), unchanged. Its heat kernel spreads the pressed stretch q s and its first moment q s z. Their ratio is the local centre of the touch seen at every place, and φ_k uses it at the segment's centre. Hand-written geometry, like the spread; nothing new is trained in the skin. Check against the designed turned arrow (16 segments, 30 touches, skin 1): MSE 0.013; mean angle error 13° on segments with |arrow| > 0.3. The skin sees the centre of the pressed stretch, not of the object.
- **Receiver:** a fresh field-port bend cell (`tentfield.Net`, 632 numbers, same inputs), copied from the scale-free rule by DAgger as `tentfield.bend` (8 / 12 / 16 segments, port tracking plan, ring noise 0.05). Then the same careful ES as LOG 11:24 (σ 0.005, lr 0.002, 2 × 12, 12 touches per size on 12 and 16, 30 generations, kept on the check set). 3 seeds. The comparison is the old cells after the same two steps (`tfield_bend_<s>_es_2_best`).
- **Density rule (CLAUDE.md, rule 11):** the bend cell is a chain with one neighbour per side, so there is no point density to average over. The arm's own "density" is the segment count, tested at 8 / 12 / 16 / 24. The drum skin is tested at 1.25 / 2.5 / 5 cm spacing.
- **Boards** (300 touches): twist receivers with the designed turned arrow, copies and ES; with the drum skin's turned arrow at 2.5 cm, and at 1.25 / 5 cm on 16 and 24; 24 also late. **Control:** the twist receivers fed arrows that are not turned (designed, and drum with φ = 0). They show whether the cells use the angle.

**Predictions:**
- **T1.** 24 segments at once, designed arrow: twist ES cells beat the old ES cells (81 / 75 / 63) by ≥ 5 points in 2 of 3.
- **T2.** 16 segments at once, designed arrow: twist ES cells within 2 points of the old ones (93 / 90 / 91) or better, 3 of 3.
- **T3.** The drum skin's turned arrow at 2.5 cm is within 6 points of the designed turned arrow on 16 and 24 (its angle is 13° off on average). At 1.25 / 5 cm within 5 points of its 2.5 cm score.
- **T4.** Unturned arrows into the twist cells cost ≥ 10 points on 24 segments in 2 of 3 (the cells use the angle).
- **Risk:** the old cells already infer the place from their neighbours' arrow lengths, so the angle may add little. Then T1 fails and T4 shows how much the cells rely on it anyway.
