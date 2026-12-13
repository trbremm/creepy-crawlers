## 2026-12-12 22:39 — Learned fly cadence in live flight

[Prediction](2237-prediction-for-learned-fly-cadence.md) · [school, weights and replay](../../fly/rhythm_handoff/school/README.md)

All three final checkpoints matched the worker-01 reference on the same six fresh mirrored scene pairs across three flight boards. Each passed all 24 fixed streams with every scored tick correct, captured 12/12 food lights, rejected 12/12 grouped lights, stayed put when sated 12/12 and kept 36/36 visual flights inside the envelope. Forced open kept every capture and lost all 12 rejections. Quiet lost all captures.

At 371 ms in the first seed-1 switch replay the light has already changed programme, but the latest short gap still fits food. The repeat at 419 ms takes evidence from .988 to below .001. It rises to .988 at 806 ms without a reset. All 16 switch sequences per seed passed. First quiet after silence took 192–250 ms across learned readers, versus 190 ms for the rule.

The wider synthetic screen gave 0, 6, 0 misses in 2,187 rows per seed. All six were seed 2 at .787 immediately after the ordered neighbour pair 84 then 112 ms somewhere in the window. Both gaps lie outside the brief. The subsequent in-band sweep had no misses. Retire cadence for this board. Next isolate pulse detection with the bearing and seed 1 fixed.
