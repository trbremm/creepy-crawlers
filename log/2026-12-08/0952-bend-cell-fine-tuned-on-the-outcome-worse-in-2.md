## 2026-12-08 09:52 — Bend cell fine-tuned on the outcome: worse in 2 of 3 seeds; it did not learn its own timing


Results of the plan in LOG 09:20 (`walk/tentport_es.py`). Cloud, 3 seeds, 40 generations each (about 21 min per seed). Boards on the same 300 test touches as before. Raw: `walk/results/feel/tport_es_<s>.json`, `tport_boards_es.json`; logs in `walk/results/feel/logs/`. Weights: `walk/runs/tport_bend_<s>_es.pt`.

**During ES** (score out of 1.7; each generation's 12 touches are new): the centre fell in all 3 seeds (first 10 → last 10 generations: 1.18 → 0.67, 0.96 → 0.82, 1.24 → 1.13). The perturbed candidates averaged far below the centre throughout (0.44 / 0.54 / 0.79). So σ 0.02 breaks the cell more often than it explores, and the rank gradient mostly learned which damage was least bad.

**Held, mean of the 3 senders** (copy from LOG 07:22 → after ES):

| Receiver seed | 16, port at once | 16, port 0.4 s late | 24, port at once | 24, late |
|---|---|---|---|---|
| 1 | 68 → **40** | 92 → 49 | 28 → 11 | 63 → 19 |
| 2 | 66 → 71 | 85 → 87 | 41 → 29 | 58 → 44 |
| 3 | 68 → 64 | 87 → 77 | 54 → 47 | 71 → 65 |

Designed port at once, 16 segments: 70 / 75 / 72 → 45 / 77 / 67%.

**Predictions:**
- E1 (≥ 80% at once on 16 in 2 of 3): **failed**, 0 of 3.
- E2 (late edge ≤ 5 points in 2 of 3): **failed**. The edge is 9 / 16 / 13 points. It shrank only because the late scores fell.
- E3 (24 segments +10 in 2 of 3): **failed**. All 3 fell.
- E4 (launches ≤ 3%): not checked beyond the scores; the boards' launch rates are in the JSON.
- E5: not checked (E1 failed).

**Reading.**
- This fine-tune did not teach the cell to wait. It damaged 2 of 3 cells; the third gained 5 points at once on 16 (about 2 standard errors) and lost on 24.
- The likely cause is the method, not the question. The step size was too large for a copied cell (perturbed candidates scored far below the centre). The 12 new touches per generation give a noisy score. And nothing kept the best centre on a fixed set.
- Lesson for the "train from the outcome" list (LOG 09:14, step 3): fine-tuning a copied part by ES needs a small σ, many touches per candidate, and a fixed check set to keep the best. ES on 408 numbers is not automatically cheap.

**Next (not started), options:**
- (a) Same ES with σ 0.005, 24 touches per generation, best centre kept on a fixed 60-touch set, 3 seeds (about 1 h in the cloud).
- (b) Give the bend cell a sense of time since the grab began (an input rising from 0). The wait could then be learned by copying a teacher that waits, or by outcome. Copying moves the 0.4 s constant into the teacher, so only the outcome version removes it.
- (c) Leave the timing to the late port for now and go to step 2 (a touch school that reads a moving arm).
