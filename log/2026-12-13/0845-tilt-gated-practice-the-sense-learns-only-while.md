## 2026-12-13 08:45 — Tilt-gated practice: the sense learns only while the body is nearly upright


Follows LOG 2026-12-13 06:56. Coordinator 07:45: go ahead with the rerun (person asleep, standing autonomy rule).

**Change.**
- `practice(..., learn_tilt=deg)`: the sense learns only while the pelvis tilts less than `deg`.
- `growth_live.py --tilt_deg`: passes that limit to practice.
- Restart-safe checkpoint `<out>.ckpt.json`: one row per finished size. A relaunch with the same arguments resumes at the next size. The container restarted twice this morning; each size takes 10-17 minutes.

**Run.** `python biped/growth_live.py --parts --getup --tilt_deg 5.7 --seed S --gens 6 --out biped/results/growth_live_tilt_sS.json`, with S = 1, 2, 3.

**Prediction.**
- Seed 2 recovers at least 14/16 on its own senses at .5 and at adult size, and the right lift recovers at every size from .25.
- Seeds 1 and 3 stay within +-2 of `growth_live_keep`.
- **Would change my mind:** seed 2 still misses the right lift at .5 or adult. That would mean the gate fixed one practice seed by luck, as practice seed 9024 hints (small bias, still 0/8).
