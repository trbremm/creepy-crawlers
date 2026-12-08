## 2026-12-08 11:24 — Field-port bend cells, careful fine-tune on the outcome: design and predictions (before running)


**Owner:** "run the field": the careful ES of LOG 09:55 / 11:06 on the field-port bend cells of LOG 11:20.

**Run.** `walk/tentfield_es.py` is `tentport_es.py` with the field-port parts swapped in: `tentfield.Net` (632 numbers), the clean-ring cell, the designed field, and the ring senders. Settings as the successful retry: σ 0.005, Adam lr 0.002, population 2 × 12, 12 touches per size (12 and 16 segments) per generation, 30 generations. The port is on at once, ring noise 0.05. Keep-best on the fixed 60-touch check set (`CHECK=1 CHK_EVERY=5 ETAG=_2`). 3 seeds, cloud. Then boards: `BTAG=_2_best python tentfield_es.py boards` (all 9 pairs, 16 and 24 segments, at once and late).

**Predictions** (from the 2-number result, LOG 11:06):
- **H1.** 16 segments, senders at once: each kept cell gains ≥ 8 points over its copy (copy means 69 / 65 / 68%), 3 of 3.
- **H2.** At once on 16, the kept cells come within 5 points of their copies' late scores (91 / 87 / 90%), in 2 of 3.
- **H3.** 24 segments at once: up in 3 of 3 (copies 31 / 23 / 27%), by less than on 16.
- **H4.** Senders stay within 5 points of each other for every kept cell on 16.
