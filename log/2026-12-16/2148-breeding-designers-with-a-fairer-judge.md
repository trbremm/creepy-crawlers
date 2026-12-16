## 2026-12-16 21:48 — Breeding designers with a fairer judge: predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L118 A whole creature resampled at any density (or jittered at 1x) starves, but lives again if every part settles its links toward its own 1x self after one remembered day: 76-97% of the exact bug's f
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 21:48: "Do your best to improve the hive". Reading taken: the hive's designers ([Hive 2.0](../../frankenbolt-horizon/DESIGNERS.md)), the branch of the hive this thread just measured. The fix comes from the selection law in [choosing/](../../choosing/README.md) (L226, PR 427): the breeder's equation applied to the breeders themselves. L118 (fired on the title) is not relevant (density resampling).

**What I measured first (development worlds 8001–8032 only, no exams):** 64 random designer genomes, each scored as `pandora.designer.breed` scores them (one child, design on one world, judged on the other 3 of the generation's batch).
- Same genome, same world, different proposal seed: fitness correlation **0.03**.
- Same genome, a different design world from the same batch: **0.17** on average over the 8 generations (0.10–0.23).

So a designer's measured fitness is almost all luck: mostly the proposal seed, partly the world. Breeding ranks 16 designers per generation on that. By the breeder's equation the response is R = h²S with h² ≈ 0.03–0.17. That explains why correct credit beat shuffled credit only 6/8 and uniform search still won on both means.

**Fix:** score each designer on k children per generation, rotating its design world through the 4 batch worlds and giving each child its own seed. Exams for breeding stay inside the batch: the other 3 worlds of the same generation. Same worlds, same genome grammar, same child budget (6 trials per child); only the breeding judge sees more evidence. By Spearman-Brown, k = 4 gives reliability ≈ 0.46 and k = 16 ≈ 0.6–0.75.

**Predictions** (frozen winners examined exactly as in `pandora/designer.py`: 12 fresh motion worlds, 3 memory lives; 8 lines):
1. k = 1 reproduces the published lineage and frozen genomes exactly (check).
2. Motion: evolved k = 16 beats evolved k = 1 in ≥ 6 of 8 paired lines and closes at least half the gap to uniform (.011907 → ≤ .01145; uniform .010982).
3. Correct credit beats shuffled credit by more at k = 16 than at k = 1 (12.0% at k = 1).
4. Memory (cross-task, never bred on): no prediction of improvement. The [memory gap](../../choosing/README.md) is individuality, and a better motion breeder need not transfer.
5. Would change my mind: k = 16 no better than k = 1 on fresh motion worlds (≤ 4/8 lines). That would mean the designer genes carry little that helps on fresh worlds, so the low h² is real and not measurement.

### First result, and a follow-up written before it runs

Pre-registered protocol, 8 lines, exam as in `pandora/designer.py` (`python choosing/hive.py`). Motion loss (×0.03 m/s²): evolved k=1 .3969 (= published .011907, lineage reproduced exactly); k=4 .3749 (5/8 lines better); k=16 **.3526** (4/8 lines better; = .010577, below uniform .3661 = .010982); shuffled k=16 .3950. The mean moved more than predicted (it passed uniform), but the line count (4/8) hit my "would change my mind" mark. Memory: k=16 .6768 vs k=1 .6841 (5/8 lines).

The exam is noisy for the same reason the breeding judge was: one proposal seed per fold. Line pairs at 8 lines cannot settle this. **Follow-up (fresh, written before running):** 32 lines (lines 8–31 are new founders and seeds), and every exam fold raised with 8 seeds instead of 1. Exam worlds are unchanged; only the measurement of the frozen winners gets sharper. Predictions: evolved k=16 beats evolved k=1 in ≥ 20 of 32 lines, and its motion mean is below uniform's. Would change my mind: ≤ 16/32.
