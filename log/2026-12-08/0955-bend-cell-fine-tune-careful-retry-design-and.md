## 2026-12-08 09:55 — Bend cell fine-tune, careful retry: design and predictions (before running)


**Owner** chose "Retry the fine-tune, done carefully" after the failure in LOG 09:52.

**Changes against 09:19** (`walk/tentport_es.py`, env `ETAG=_2`, `CHECK=1`; code: a fixed check set and keep-best, one line why: 09:52 had no guard against drifting down):
- σ 0.005 instead of 0.02, so perturbed candidates stay near the centre.
- 12 touches per size per generation (24 in all) instead of 6, with the same touches for every candidate.
- 30 generations, population 2 × 12.
- A fixed check set of 60 touches (30 on 12 segments, 30 on 16; seed 130,000 + n), never used for the gradient. It scores the starting copy and the centre every 5 generations. The best on it is kept as `tport_bend_<s>_es_2_best.pt`. If nothing beats the copy, the copy is what is kept.
- Port on at once, designed spot from the true touch, noise 0.05, no clock, as before. 3 seeds, cloud, about 35 min. Then boards for the `_best` cells (`BTAG=_2_best python tentport_es.py boards`).

**Predictions:**
- **R1.** The perturbed candidates average within 0.1 of the centre's score (they were 0.4–0.7 below in 09:52).
- **R2.** In 2 of 3 seeds, the best kept cell beats its copy on the check set by ≥ 0.1 score (about 6 points held).
- **R3.** On the boards (senders' ports at once, 16 segments, mean of 3 senders), the kept cells gain ≥ 5 points over the copies (68 / 66 / 68%) in 2 of 3 seeds. They stay below the late-port copies (85–92%) in 3 of 3: I expect a gain, not that they learn the whole wait.
- **R4.** No seed is worse than its copy by more than 3 points on 16 (the keep-best guard).
