## 2026-12-16 22:50 — Does a newborn keep the donor's bearing while rolling?

"Try passing the learned spring signs through Mendel to a newborn and see if it retains the preference when free to roll."

Prediction before running. Lookup L220 and the [fixed replay](2239-heading-transfer.md)
suggest the signed spring sum sets the first moving command. Reuse Pandora's
seam worker and birth twin. Test composability by passing only initial signs
through Mendel. Expect median error under 5° against the released donor and
over 30° for reset and equal-count shuffle. I expect the copy to stay nearer
the donor than either control in median endpoint distance at 15 s, even if
velocity feedback turns both away from the original command. If the copied
net bearing is over 45° away from the donor's release heading on median,
I would drop the claim of sustained directional preference. Compare moving
commands and net motion separately, with plasticity active. Require exact
continuation after a brain restart.

### What survived the release

One standard T1 geometry, 24 distinct maps. All 96 first commands moved.
The copy finished closer to the donor than both controls on **24/24**
bearings. The largest copy endpoint gap was 17.5 mm after a 120° push.
The 195° push left only 2.9 mm between endpoints but the last delivered
directions were 17° and 287°. Similar displacement can hide different turns.

| Arm | First command error | Net bearing error at 15 s | Net distance | Endpoint gap to donor | Moving on last tick |
|---|---:|---:|---:|---:|---:|
| Experienced | 0° | 3.61° | 148.76 mm | 0 mm | 19/24 |
| Inherited | 0.94° | 3.39° | 147.73 mm | 3.37 mm | 20/24 |
| Reset | 84.19° | 91.51° | 7.97 mm | 149.29 mm | 0/24 |
| Shuffled | 73.52° | 102.20° | 17.51 mm | 139.61 mm | 8/24 |

Medians across bearings. Errors use the donor's unrounded first free command
as reference, shortest arc, clockwise from +x. Net distance is straight
from start to finish. Tiny displacements make control bearings less useful.
The copy's worst first error was 2.51°. At 1, 5, 10 and 15 s its median
net bearing errors were 0.98°, 2.26°, 3.43° and 3.39°. At those same ticks
its moving commands missed the original heading by 1.07°, 7.36°, 8.86°
and 6.67° on median (24, 24, 22 and 20 moving). Four issued zero at 15 s.
The 19 pairs both moving then differed by 4.45° on median. The copy made
30 median flips, with 21 of 107 signs differing from birth on median.

### How to challenge it

From the repository root, use a fresh output directory for growth.

~~~powershell
python -m pandora grow "Try passing the learned spring signs through Mendel to a newborn and see if it retains the preference when free to roll." --body Frankenbolt --test seam_inheritance --out scratch-inheritance
python -m pandora verify frankenbolt-dents/inheritance
python -m unittest pandora.test_seam_inheritance
~~~

[Pandora](../../pandora/seam_inheritance.py) repeats birth 0 (seed 16122026),
2 s rest, 4 s at 5 cm/s and 120 s quiet, checking signs and heading against
the rings-on [replay](../../frankenbolt-dents/transfer.json). The donor
continues from that state. [Mendel](../../mendel/seam_inheritance.py)
validates one integer ±1 for each fixed founder bond. Siblings get those
signs, all positive signs or a permutation seeded with 16122026 plus push
degrees. The [initializer](../../volumes/seam_inheritance.mjs) sets the
latches at growth. No donor bend, activity, familiarity, ring state, load,
time or flip count crosses. Newborns start at zero without settling.
Donor age and residual activity can still affect individual commands.

The supplied seam rule stays plastic. Each isolated ring worker senses its
own twin velocity every 100 ms. Familiarity and bend change the motor field,
and the existing T1 encoder limits and rounds the command. Each fresh 4 m
square twin starts at rest in the centre and takes 20 physics steps per
command, light zero. No planner, model, cached response or hardware.
The worker blocks and counts network calls. At 7.5 s restart a new process
from the brain checkpoint and reconstruct the twin by replaying the delivered
prefix. Require exact remaining rows and final state in all 96 runs.

[Request](../../frankenbolt-dents/inheritance/request.json) ·
[Summary](../../frankenbolt-dents/inheritance/summary.json) ·
[Genomes, sampled rows and full trace hashes](../../frankenbolt-dents/inheritance/trials.json).
Tick 1 is the first command with position after 0.1 s. Ignore headings when
allowed motor is zero. This is a lead on one body and one world. We supplied
the extraction and reproduction procedure. No evidence yet for autonomous
inheritance, other spring orderings, sustained travel beyond 15 s or hardware.
