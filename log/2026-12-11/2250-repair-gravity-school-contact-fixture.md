## 2026-12-11 22:50 — Repair gravity school contact fixture

The first run produced 0/256 intended obstacle contacts, so its obstacle results do not test the prediction. The walls were compiled as non-colliding static geoms and then moved/enabled at runtime. Replace them with compiled collidable mocap bodies, position them at the foot before forward dynamics, and retain every pose, training seed, predictor, threshold and evaluation unchanged. Save the original and corrected results separately. Require reported contact force before interpreting localization; remaining missed contacts will be counted and reported rather than silently discarded.

