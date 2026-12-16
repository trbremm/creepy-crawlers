## 2026-12-13 06:22 — Replay two supported palm lifts on main


[Try the knee check](../../docs/biped/two-palms.html) · [Prediction before selection](0600-prediction-for-first-shoulder-offset-before.md) · [Scores without replay frames](../../biped/results/toddler_first_offset_scores.json)

The local lab's resolved two-palm experiment asks whether changing just the first landing leaves enough support to lift the opposite palm. Its [frozen joint targets](../../biped/toddler_return_reference.json) come from the earlier single-lift trial. The local source snapshot 153b024f pins the probe, imports and original results from the working tree at 518229e2. I extracted the used geometry, feedback servo and scorer into [toddler_pair.py](../../biped/toddler_pair.py) and added the kneeling morphology to the main spatial body at 739f8ca9. The upright growth school remains separate.

Run with MuJoCo 3.3.7, NumPy 2.5.4 and OMP_NUM_THREADS=1, with fresh output paths.

```
python -B biped/toddler_first_offset.py --out pair.json
python -B biped/export_toddler_pair.py --out pair.js
python -B biped/human_spatial_demo.py
```

The first command produced byte-identical JSON at source and on the integration branch, including all 18 development trials and 12 held-out trials (SHA-256 c40c1f48fd7b8dda7f151860a66d076dd575ce252287e954600e366030598f32). These repeat the worker's trials. The adult regression passed 87 actuator checks with zero mirror position error.

The six offset scales 0, .75, .875, 1, 1.125 and 1.25 passed 0, 3, 3, 2, 0 and 0 of three development starts. Minimum support during entry broke the tie for .75. The planted shoulder pitch and roll changed from +4° and −4° to +3° and −3° on the first landing only. On 6711, 6713 and 6717 with both physical sides, the smaller offset passed 6/6 and the original passed 2/6. Both finished loaded. The original lost knee load before the second lift in two mirrored pairs.

**Watch 4.348 s.** In 6711 left first the lighter knee region carries 6.43% of body weight at 3° and zero at 4°. The replay includes this extra 2 ms physics sample between ordinary 20 ms frames. All 2,103 ordinary frames matched the worker's three exported trajectories. The measured loads are for scoring. A timed joint servo uses joint angles and rates throughout one uninterrupted MuJoCo run. This establishes two scripted supported lifts on a narrow jitter range. Repetition and learned control remain open.

The selected runs had zero clipped command ticks after 1.4 s. The two failing control pairs had 283 and 63 clipped ticks per side. These counts alone do not establish which failure came first.
