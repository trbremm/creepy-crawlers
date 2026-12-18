# Which detail pays for a larger brain?

#303 at 51b5b370. Follow the open problem in #302 and #301 from the
Oppenheimer brief. Preserve the shared tissue, cold sessions, external
exam and separate reading of actual drawings. L20 suggests checking
the information limit. Give one control the location of the nuisance
for allocation only. Never supply that mask to an experimental pupil.

Before measurement. Three orders and locations (11,29,47). One interval
of 24 teaching pictures with a 600-division budget for every arm.
Choose 360 patches randomly from the low-range training patches below
the inherited 0.12 split threshold. Put neutral gray 127 there on both
sides of the exam. Compare neutral training with checkerboards of 0
and 254 at those same addresses. Either flip polarity independently
on each exposure, hold it constant or bind it to animal identity.
No shift in local average. Use the same positions and training examples
for every arm per seed. The exam withholds the original 12 combinations.
Report whole image error and error outside the distractors separately.

Compare peak range, centered prediction, cue-scrambled prediction and
mask-informed peak as an allocation reference. Estimate how well
the other examples sharing a cue predict a patch's subpixel differences,
relative to ignoring that cue. Take the best of three slots. Use peak
as a tie break. Allocate at most 600 eligible regions, same budget
and same weight training in each arm. Expect fewer wasted sites and
better independent drawings on flicker and fixed texture. Spurious
animal-linked marks may defeat the rule. Test actual independent and
self captions and save failures. In a separate fork remove a previously
reliable distraction and check whether location changes on fresh evidence.
No claim for unrestricted semantics, new poses or biological learning.

## Second observation after seeing the first misleading marks

Seed 11 prediction spent 0/360 on constant interference, 140 on
flicker, 360 when polarity followed subject. Extra evidence needed.
Give each training cue a second view for allocation only. Same 24
original weight updates in all arms. The second view either repeats
the linked camera (deterministic control), independently flickers at
the same locations, or flickers with the underlying subject shifted one
pixel horizontally. The latter uses white fill on the left before
applying the same interference. External intervention supplies variation,
never a clean frame or mask to the learning arm.

Compare subtracting squared subpixel disagreement between views from
leave-one-out predictive savings with the simpler option of predicting
from averaged observations. Expect no relief on replay, fewer false
allocations and lower error when the misleading link is broken, and
some loss if the subject moves. Reuse the original 12 exams and all
three placements. Do not select the best arm after the fact. Check
whether independent captions also benefit. Exploratory, same subjects.

## Observations

[Replay and pictures](../../escher/noise/README.md). Run python -B -S -m pandora noise-report.
Three runs per row with 12 withheld combinations each. Error is mean
absolute RGB difference in byte units. Outside excludes all masked
positions. Captions are exact three-slot matches on separate teacher
pictures. Own drawings scored 36/36 in every row, even on failure.

| Input and placement | Checker splits, mean | Error | Outside | Captions |
|---|---:|---:|---:|---:|
| Neutral prediction | 0 | 16.00 | 12.74 | 36 |
| Fixed prediction | 0 | 16.00 | 12.74 | 36 |
| Flicker peak | 360 | 25.53 | 21.52 | 26 |
| Flicker scrambled | 246.3 | 24.56 | 21.65 | 20 |
| Flicker prediction | 142.3 | 19.41 | 15.90 | 33 |
| Linked peak with supplied mask | 0 | 16.04 | 12.75 | 36 |
| Linked prediction or replay | 360 | 30.44 | 21.47 | 36 |
| Changed view average | 342.3 | 29.59 | 20.89 | 36 |
| Changed view penalty | 5 | 16.17 | 12.86 | 36 |
| Subject moves, average | 354.3 | 30.72 | 22.02 | 36 |
| Subject moves, penalty | 5 | 18.33 | 15.79 | 36 |

Each study used Mendel-validated development and the disconnected live
volume. At 600 divisions each had 30,600 sites and 163,200 contacts.
Prediction selects the best positive leave-one-out squared error saving
over three cue slots per region. The penalty subtracts squared inter-view
differences after removing each patch mean per channel. Averaging uses
the same two observations. Both teach weights on the first alone.
The other 24 views cost camera time and extra calculation. The external
camera and examiner know the mask. Only the informed control receives it.

Two neutral intervals after linked prediction left 0,1,0 of 360 checker
regions divided. Restart matched uninterrupted state in all three trials.
The saved changed-view pupil regenerated its puppy from cold storage and
identified the image. Cutting the shared path removed all three labels.

Prediction alone rewarded a reliable shortcut. Even independent captions
missed this failure. Reduced outside error supports better placement.
Motion raised error despite equally few checker splits. Three placements
reuse the same teaching set, so this is a lead. The protocol supplies
paired views and a fixed penalty. It cannot tell whether stable texture
matters or whether a pupil would seek new evidence. Next give the volume
a costly optional look, compare with matched random requests and withhold
new textures and motion directions. Codex assisted design and analysis.
No model or hive supplied runtime choices.
