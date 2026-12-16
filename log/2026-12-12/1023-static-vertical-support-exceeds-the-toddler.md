## 2026-12-12 10:23 — Static vertical support exceeds the toddler spine motor cap

Ran `python biped/toddler_four_support_probe.py --preload --out biped/results/toddler_four_preload_20261212.json`
on the same posed body and perturbations, with three start seeds and their
reflections, quiet and shoved (12 live episodes).
[Prediction](1022-prediction-for-static-load-on-the-four-toddler.md) ·
[Raw traces](../../biped/results/toddler_four_preload_20261212.json).

The vertical allocation places 51.7% of the weight on the palms. It asks
the lower spine pitch motor for 155% of its configured limit. The benchmark
clips the preload and local servo to the existing motor limits. The
preloaded pose held in 0/3 quiet starts and 0/6 shove starts. Quiet pelvis
drop reached 20.7–20.8 cm and every episode eventually contacted the floor
with something other than the intended palms and soles.

The isolated force calculation rules out this particular vertical
allocation with these torque limits. It leaves frictional allocations and
other poses open. In a subsequent body test, compare hand-and-knee support
and a less extended trunk before asking a reaction to stabilize the
hands-and-feet pose. Record lumbar effort against the same limit and
eventual shoulder and hand loads during transfer. Carry the mirrored front
and rear sensory ports into those experiments.
