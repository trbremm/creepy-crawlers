## 2026-12-08 11:06 — Bend cell fine-tune, careful retry: results; with the port on at once the cells now hold 78-90% on 16 segments, close to the hand-set wait


Results of the plan in LOG 10:10 (`walk/tentport_es.py`, `ETAG=_2 CHECK=1`). Cloud, 3 seeds.

**One change on the way.** The first launch (σ 0.005, Adam lr 0.01) was stopped after 2 generations: seed 2's centre fell from 1.26 to 0.14 in one step. Adam's first steps move every one of the 408 numbers by about lr, which is larger than σ. Restarted with **lr 0.002**. Stopped logs: `walk/results/feel/logs/aborted/`.

**ES** (30 generations, 24 touches per generation; fixed 60-touch check set, score out of 1.7):
- Check set, copy → best kept: 1.485 → 1.615 (gen 24), 1.303 → 1.615 (gen 24), 1.388 → 1.615 (gen 29).
- All three bests are exactly 1.615, which looked suspicious. Most likely it is the check set's ceiling (the touches that can be held, all held). The boards below are on other touches.
- Perturbed candidates averaged 0.24 / 0.18 / 0.07 below the centre (09:52: 0.4–0.7).

**Boards** (`tport_bend_<s>_es_2_best.pt`, the 3 senders' ports, 300 test touches; `walk/results/feel/tport_boards_es_2_best.json`). Held, mean of 3 senders:

| Receiver | 16, at once: copy → ES | 16, late: copy → ES | 24, at once: copy → ES | 24, late: copy → ES |
|---|---|---|---|---|
| 1 | 68 → **82** | 92 → 89 | 28 → 43 | 63 → 54 |
| 2 | 66 → **78** | 85 → 91 | 41 → 49 | 58 → 77 |
| 3 | 68 → **90** | 87 → 89 | 54 → 66 | 71 → 57 |

Per pair on 16 at once: 81–84 / 78–79 / 88–91%; the 3 senders are within 3 points of each other for every receiver. Designed port at once on 16: 92 / 89 / 94%. Launched ≤ 0.3%.

**Predictions (10:10):**
- R1 (perturbed within 0.1 of the centre): **failed**, 1 of 3.
- R2 (best beats copy by ≥ 0.1 on the check set in 2 of 3): **held**, 3 of 3. This is optimistic, since the same set picked the best.
- R3 (≥ +5 points at once on 16 in 2 of 3; still below the late copies): **gain held, 3 of 3 (+12 to +22).** "Below the late copies" held in 2 of 3. Seed 3 at once (90%) beats its own copy late (87%).
- R4 (no seed worse than its copy by > 3 on 16): **held.**

**Reading.**
- Done carefully, fine-tuning on the outcome works. With the port on at once, the evolved cells hold 78–90% on 16 segments, close to what the hand-set 0.4 s wait gave the copies (85–92%). The wait is no longer needed on 16 segments: one hand-written constant fewer.
- On 24 segments (never trained) the gain is smaller and uneven: at once +8 to +15; late is mixed (−9 to +19).
- What made the difference against 09:52: σ 4× smaller, Adam lr 5× smaller, twice the touches, and keep-best on a fixed set. Lesson: for a copied cell, ES must take small steps, and keep-best is a needed guard.
- E5's question (does the evolved cell move less at the start?) is not yet checked.

**Next:** these weights are for the 2-number port. The tentacle is moving to the field port (LOG 10:40); the same ES can be run on the field-port bend cells if the owner wants.
