## 2026-12-14 13:36 — Toddler takes ten steps with weight transfer


[Watch seed 11](../../biped/results/toddler_crossing.gif) at 1.85 s as orange
clears the floor. Floor marks are 10 cm apart. The first landing at 2.208 s
advances 54.6 mm. [Demo data](../../biped/results/toddler_walk_demo.json).

From the root with NumPy and MuJoCo 3.3.7, use fresh filenames.
Pillow is optional for GIF export.

~~~powershell
python -m pandora run biped/toddler_walk.py --check --out walk-check.json
python -m pandora run biped/toddler_walk.py --gif crossing.gif
~~~

[Controller](../../biped/toddler_walk.py) and [18 live runs](../../biped/results/toddler_walk_20261214.json).
The unchanged free toddler starts upright with bent knees and the stance
probe's small random velocities. One alternating schedule supplies ankle
targets and a share of support for each leg. Smoothing the support point
forward and backward in time starts the sideways motion before liftoff.
A whole-body acceleration tracker uses simulator state, approximates task
accelerations without Jacobian derivatives and requests joint torques
every 2 ms. Only the motors act on the body. No root pushes or resets.

Three seeds (103, 137, 181), each paired with its reflection. All six
walks met the [advance, support and settling criteria](1334-first-upright-toddler-crossing.md)
for ten alternating steps. Minimum peak supported clearance 12.59 mm.
Pelvis advanced 0.4945 m to four decimals and finished below 0.21 mm/s
at 11.198 s. Peak command below 58% of its motor limit. Reflections
are symmetry checks, not independent samples.

Keeping the foot and load schedules but zeroing the lateral COM target
gave one landing then a fall at 1.998-2.030 s in all six. Raw requests
during these failures reached 259-797 times motor limits before MuJoCo
clamping. The solver can become ill-conditioned outside the walking pose.
The old posture servo targeting this same bent start fell at 1.302-1.388 s
in all six. No test of getting up, rough ground, disturbances, learning or
growth. Next delay the lateral target without removing its amplitude
to distinguish anticipatory timing from lateral travel. A future local
balance part should replace that target and retain the landing checks.
