# Contact reward for live training: predictions written before running (2026-12-05 13:20)

Setup:
- Stream game; hand brain, redesigned muscles.
- Tuner: 30 s windows, 30 simulated minutes, seeds 1–3, on 8 and 16 segments.
- The final settings are judged on 20 fresh games (seeds 101–120) by the plain objective: eaten − 2 × knocked away.

Score arms:
- **plain:** eaten − 2 × lost.
- **contact:** plain + 0.05 × segment-seconds of contact with the held ball.
- **meal:** plain + 0.05 × the segment-seconds of contact during each carry, paid only if that ball is eaten.

Predictions:
1. **contact** beats **plain** on the final judged score in at least 2 of 3 runs, on both lengths. Same for **meal**.
2. Hugging trap check: in at least one **contact** run, contact time per window rises while eating falls. **meal** shows this in none.

**Note before running (13:45).** The first attempt exposed a bug: in long games the arm could hold a ball it couldn't deliver, forever. In the 30-minute runs eating went to 0 in the second half, and one run crashed on WASM memory. Holding a ball also earns contact reward, so the bug would have favoured the contact arm.

Fix, before any results were used: after 6 s of carrying, the arm lets go and can't re-grab that ball for 3 s. Every arm, the default baseline included, is rerun with the fix. The predictions above are unchanged.

## Results (14:10)

Judged on 20 fresh games, score = eaten − 2 × knocked away. Default settings: 177 (8 segments), 129 (16 segments).

| Arm | 8 segments, seeds 1/2/3 | 16 segments, seeds 1/2/3 |
|---|---|---|
| plain | 194 / 170 / 202 | 117 / 129 / 154 |
| contact | 194 / 170 / 102 | 120 / 153 / 154 |
| meal | 194 / 170 / 139 | 117 / 147 / 154 |

1. **contact:** better than plain in 2 of 3 runs on 16 segments, none on 8 → **failed** (both lengths were required). **meal:** 1 of 6 → **failed**.
2. **Not diagnostic.** Eating falls while contact time rises in the second half in every arm, plain included (8 segments, seed 3: plain eats 6.1 → 3.2 per window with contact 4.1 → 8.4; contact arm 6.1 → 1.8 with 4.1 → 9.3; meal arm 6.1 → 2.2 with 4.1 → 10.5).

Why: a contact term of about 0.3–0.5 points per window seldom flips a decision. 3 of 6 contact runs and 5 of 6 meal runs ended with exactly the same settings as plain.
