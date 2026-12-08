## 2026-12-08 10:19 — Field port results: parts trained apart, with no shared teacher, join through a geometric code; 96-segment bodies hold their timing


Follows the design in LOG 2026-12-08 10:05. Runs in the cloud, 1 run per seed.

**Run.**
- `CODE=rot|dip JOB=body|invert SEED=1..3 python ribbon/fieldport.py` (4,000 steps; about 4 minutes each, 4 at a time).
- Then `CODE=rot|dip python ribbon/fieldport.py boards`.
- Files: `ribbon/results/field_*.json`, logs `ribbon/results/logs/field_*`, weights `ribbon/runs/field_*`.

**Parts (on their own; strict share / phase-free share).**
- 5 of 6 learn in each code (all 12 training slices followed). **Invert seed 1 fails in both codes** (loss stuck at 0.49–0.50). That is the same seed trap as in gait rounds 1 and 2, even though the read-out and port are different here.
- On their own at 96 slices (with no ports), most parts fade (0.2–0.9). But **with a field port every 6 slices, the `dip` parts carry 96 slices better**: body 0.94 / 1.00 / 1.00, invert s2 1.00, invert s3 0.56. For `rot` the numbers are 0.42–0.80 strict. So the port itself cleans the signal up: it reads only the slice's arrow and writes it back as a clean pattern.

**Pairs (6 + 6 slices, every ordered pair of learned parts across seeds and jobs, 20 pairs per code).**
- Through a field port: **20 of 20 join, strict and phase-free, in both codes.**
- Joined directly (no port): 7–10 of 20 strict, 11 of 20 phase-free.

**Random boards (20 per length, 6-slice pieces from the 5 learned parts, at least 2 different parts per board).**

| | 24 seg: strict all | 24: phase-free all | 96: strict all / median | 96: phase-free all / median | 96: tail amp | 96: tail phase |
|---|---|---|---|---|---|---|
| **dip, field port** | **20/20** | **20/20** | **8/20** / 0.97 | **17/20** / 1.00 | 0.96 | **+3°** |
| rot, field port | 20/20 | 20/20 | 0/20 / 0.64 | 0/20 / 0.66 | 0.72 | −19° |
| dip, direct | 3/20 | 3/20 | 0/20 / 0.12 | 0/20 / 0.13 | 0.05 | – |
| rot, direct | 3/20 | 4/20 | 0/20 / 0.12 | 0/20 / 0.17 | 0.17 | – |
| *sandwich parts + reference port (LOG 09:50)* | *4/20* | *14/20* | *0/20 / 0.25* | *0/20 / 0.81* | *0.89* | *−72°* |

**Predictions (10:05).**
- F1 held: 5 of 6 learn in each code.
- F2 held: 20 of 20 pairs in both codes.
- F3 held, and beyond it: 20 of 20 at 24 segments, against the 14 predicted.
- F4 **failed, the other way round**: `dip` beats `rot`. Its tail phase is +3° against −19°, and 17 of 20 boards are followed phase-free against 0 of 20. The `rot` parts are weaker parts (they fade even with ports on their own: 0.42–0.80), probably because they must keep two numbers right instead of one.
- F5 held: direct joins fail (3–4 of 20 at 24).

**Reading.**
1. **Parts trained apart, with no shared reference or teacher, joined across seeds and jobs** (20 of 20 pairs, 20 of 20 bodies of 24). This is the first time in this project that composition has worked without the parts first learning one shared code. Here the code is defined by geometry, as the arrow of activity across the ring, so every part speaks it.
2. **The timing problem from this morning is gone in `dip`.** At 96 segments with 15 joins, the tail is +3° from the design, against −72° through the reference port. 8 of 20 bodies are followed exactly, against 0 before.
3. **Why it works, honestly.** The field port is not a trained volume. It is a fixed rule: it reads one number (the arrow) from the slice before it and writes a clean, standard pattern. This is hand-made, though not tuned to any part: it is a sum over places. So it is also a restorer: whatever else a part does, only the arrow crosses, and it is rewritten fresh at every join. That may be most of the gain, and in this light it is an insulator and a restorer in one.
4. **Not tested yet:**
   - a port made of passive, physical points instead of a computed read-and-write;
   - parts turned about the axis (the arrow is relative to the shared x axis);
   - parts with different numbers of points;
   - other tasks (carries, the tentacle).
