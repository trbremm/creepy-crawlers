## 2026-12-12 06:27 — First human biped lift stalls at weight transfer

Ran `python biped/human_walk_probe.py --out biped/results/human_support_probe.json`
with MuJoCo 3.3.7 and NumPy 2.5.4. The [prediction](0623-prediction-for-the-human-biped-support-to-lift.md)
sets the same 0.30 m/s desire in all four arms from 200 ms onward. The
[raw report](../../biped/results/human_support_probe.json) gives every outcome
and all six neutral-arm input traces at 2 ms intervals. No training.
The module entry point `python -m biped.human_walk_probe` reproduced the
entire report byte for byte.

**Isolated generated replay.** Contact and instantaneous load both authorized
the sustained and 20 ms samples, whose terminal inputs were identical. The
60 ms persistence reference authorized only the sustained history. Reload,
missing pressure, zero desire and reset all cleared its output.

**Fixed replay on recorded physics inputs.** Recorded the neutral-urge arm
and replayed each immutable trace through all four readers. Touch authorized
at 200 ms in 6/6. Instantaneous and sustained load authorized in 0/6 each.
All histories started at 0.486–0.491 body weights on the prospective support
sole and 0.509–0.514 on the prospective swing sole at the point where touch
authorized. The strongest transfer occurred at the end of each recording.
These are peak support and minimum swing loads over each history, in body
weights. Mirrored readings agree to the shown precision.

| Seed | Lift sides | Peak support | Minimum swing |
| --- | --- | ---: | ---: |
| 101 | right, left | 0.675 | 0.313 |
| 202 | right, left | 0.679 | 0.311 |
| 303 | right, left | 0.676 | 0.312 |

**Closed-loop physics.** The same three velocity perturbations and their
reflections were run in each arm. The pelvis was free and the simulation
used joint torques and natural contact throughout. Each row has six
trials (three seeds, two mirrored sides). The joint servo held both
contacts at 200 ms in every case. Both contacts persisted through 900 ms
in all arms. The touch arm reached at most −0.99 mm of whole-sole clearance
while the opposite foot bore the scoring load. Across all arms the deepest
sole compression was under 3 mm. No full-foot lift separated from the floor.

| Reaction source | Lift requests | Supported lifts | Falls by 900 ms |
| --- | ---: | ---: | ---: |
| Opposite sole touch | 6/6 at 200 ms | 0/6 | 0/6 |
| Instantaneous load | 0/6 | 0/6 | 0/6 |
| Sustained load | 0/6 | 0/6 | 0/6 |
| Neutral urge | 0/6 | 0/6 | 0/6 |

**Decision.** The live prediction of at least four supported lifts was
rejected. The ankle-roll transfer moved load in the expected direction while
both feet remained in contact. The body supplied neither the 0.75
body-weight support nor the 0.20 maximum swing load posed to the reader,
even for one sample. The live test rejects touch alone as a trigger for
this lift action and leaves pressure history's live sufficiency open.
The next comparison should record matched free-body transfers that
actually unload the swing sole, then compare brief and sustained histories
at the same terminal load and desire before training the gate. If that
cue appears without any supported lift under a forced urge, check the
lift movement on those same starting states.

**Scaffold retirement.** Replace summed contact solver normals at
`diagnostic_sole_loads` with calibrated per-sole pressure patches once
they preserve transfer sign, threshold crossings and timing on matched
double-support and loaded-release histories. Replace `LiftUrge.update`
with a frozen reaction part only after it preserves rise, release, invalid
input and zero-desire behavior in fresh matched recordings and improves
or matches supported-lift outcomes live against the same movement parts.
The ankle-roll transfer and the joint-target lift sit downstream of the
reaction port. Replace them with motor parts after they independently
demonstrate unloading and then clearance from matched free-body starts.
Use whole-body pose only for scoring. The pelvis received no force or
prescribed motion during any trial.
