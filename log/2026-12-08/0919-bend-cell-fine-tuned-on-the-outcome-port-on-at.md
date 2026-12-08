## 2026-12-08 09:19 — Bend cell fine-tuned on the outcome, port on at once: can it learn its own timing? Design and predictions (before running)


**Why.** LOG 07:22 and 09:14: the ported boards hold 64–75% on 16 segments when the port is on at once, but 82–93% when a hand-set delay switches the port on 0.4 s into the grab. The touch is already over by then, so the delay is about the bend cell's timing, not a "settled touch" signal from the sender (step 1 of the 09:14 ranking, corrected). The exact rule gains only 7 points from the same delay (82 → 89%).

**Run.** `walk/tentport_es.py` (new). Start from the copied port bend cell `tport_bend_<s>_trk` (s = 1, 2, 3). ES on all 408 numbers: antithetic, population 2 × 12, σ 0.02, Adam lr 0.01, 40 generations. Each generation draws 6 new touches on 12 and on 16 segments, and every candidate sees the same ones. The port is the designed spot from the true touch, **on at once**, noise 0.05; there is no clock input. Score per episode: held 1 + caught 0.5 + touching at the end 0.2 − launched 1 (as `tentglue.py`). About 20 min per seed, 3 seeds in parallel, cloud. Then `python tentport_es.py boards`: the evolved cells with each of the 3 senders' ports, at once and 0.4 s late, on 16 and 24 segments (24 never trained); 300 test touches as before.

**Predictions:**
- **E1.** With the senders' ports on at once, 16 segments, the evolved cells reach ≥ 80% (mean of the 3 senders) in 2 of 3 seeds. Before: 68 / 66 / 68% (means).
- **E2.** The late port's edge shrinks: late minus at-once ≤ 5 points on 16 in 2 of 3 seeds (before: +20 to +27).
- **E3.** 24 segments, port at once: up ≥ 10 points over the copy in 2 of 3 seeds (copy means 28 / 42 / 54%).
- **E4.** Launches ≤ 3% everywhere (the score punishes them).
- **E5 (how).** If E1 holds, the evolved cells move less in the first 0.4 s of the grab than the copies, measured as the mean muscle command difference (aR − aL) over that time. (To check only if E1 holds.)
- I am unsure: ES on glue alone gave +2–5 points before (LOG_tentacle 12-06). With 12 touches per generation and 40 generations, a gain under 5 points will not be separable from noise.
