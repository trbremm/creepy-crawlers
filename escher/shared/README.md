# A drawing read by the same memory

[Open the offline toy](../../docs/shared-picture/index.html).
Choose a puppy, a blue frame and a dot on the right. Draw, describe,
switch the picture and describe again. The menus stay put. The switch
replaces just the central pixels with a drawing from the same pupil.
Blank paper should leave the reader undecided.

| First held-out combination | Another held-out combination | Exchange puppy and dog contacts |
| --- | --- | --- |
| ![Plain puppy](connected/scene-0.png) | ![Blue frame, dot on right](connected/scene-2.png) | ![Same plain request after exchange](connected/exchanged.png) |

## Run from the repository root

Use Python 3.13 with NumPy and Node 22.17 or compatible. No local
language model, dictionary or network connection is needed. The
browser toy needs only the repository files in docs.

~~~powershell
python -B -m pandora shared-picture --draw "Draw a puppy." --output puppy.png
python -B -m pandora shared-picture --draw "Draw a puppy in a blue frame with a dot on the right." --output blue.png
python -B -m pandora shared-picture --describe blue.png
python -B -m pandora shared-picture --describe escher/shared/connected/scene-5.png
python -B -m unittest pandora.test_shared_picture
~~~

Use fresh output names. The reader accepts the school's 80 by 80
unfiltered RGB PNG encoding. Names never reach it. Change puppy to
dog, cat or rabbit, blue to red and right to left. Frame and dot are
optional. Other sentences are outside this transducer.

To repeat all training and controls, add Playwright, Edge and Segoe UI
Emoji. Compare the four image hashes in the [report](connected/report.json)
first. Changing the installed font can change the teacher.

~~~powershell
python -B -m pandora shared-picture --school new-school
python -B -m pandora shared-picture --pupil new-school/pupil.json --draw "Draw a puppy." --output again.png
python -B -c "from pathlib import Path; from pandora.shared_school import run; run(Path('first-layout'),False)"
~~~

The last command repeats the original wiring mistake in [run](run/report.json).
Rebuild the browser code from the corrected seed 11 checkpoint with
`python -B -m pandora.shared_browser`. The browser uses one pupil for
both buttons. The command line restores identical contacts in two
separate processes so a remembered request cannot cross over.

## Follow one signal

1. A fixed grammar supplies three input addresses. A sign pattern spreads
   each across 16 contacts. No word names or pixel locations meet in the parser.
2. Mendel validates the Escher founder and grows an 80 × 80 × 3 × 3 spring
   graph. The axes are horizontal position, vertical position, color and
   depth. Four steps of the existing voice dynamics carry a signal between
   opposing faces. Motion and fatigue reset at each exposure.
3. Practice sends each teaching image inward. A local error update changes
   the 16 contacts at each face site. The same 307,200 learned values
   subsequently drive the picture outward and read it inward. The pupil
   checkpoint holds the genome and those contacts. Its size exceeds that
   of the source images. This experiment claims no storage saving.
4. For reading, the same field carries pixels back. A fixed least-squares
   solver finds the input activity that best explains them using the same
   weights. Three competitions select tokens. The supplied grammar adds
   the sentence structure. The solver and slot definitions are scaffolding.
5. The examiner withholds 12 of 36 combinations, grades each drawing against
   the corresponding picture, and describes both original and recalled
   images independently. The [log](../../log/2026-12-18/1103-shared-puppy.md)
   explains why scoring self-descriptions alone would have fooled us.

Each animal has one exemplar. The puppy comes from
[WhitePuppy.gif](https://commons.wikimedia.org/wiki/File:WhitePuppy.gif)
by Orangemonster2k1, released into the public domain. The other studies
use the local Segoe UI Emoji font. The external school adds frames and dots.
Every animal appeared during practice. Puppy and dog are distinct tokens.
The pupil may recognize the puppy by grass, color or style alone.

## Can grass fool the reader?

Yes. Keep only the green pixels in the toy and ask for a description.
Then draw again and remove them. In the first school, the green region
alone was enough for the puppy answer. It includes a silhouette.
Read the [probe results](color.json).

A separate [background school](background/report.json) tried to teach
that the animal and the background can vary independently. It uses
the same number of plastic contacts. Extra supplied ports let a pupil
report an empty scene and the background. Training changes all the
animal examples between green and white. The fixed control repeats
the original coupling for the same lesson count. Neither the threshold
nor the mask goes into the brain.

~~~powershell
python -B -m pandora.shared_probe
python -B -m pandora.shared_background new-background
python -B -m pandora shared-picture --pupil escher/shared/background/pupil.json --draw "Draw a puppy on green in a blue frame with a dot on the right." --output green.png
~~~

Compare [white](background/scene-0.png), [green](background/scene-1.png)
and [an empty green scene](background/scene-25.png). The white picture
has stray pigment. The mask still carries the shape of the puppy.
Two of three pupils lost some original readings. This school stays
experimental and the toy retains the first corrected pupil.

## Council work

All fronts share a destination. Each proposed replacement should identify
the sensation, learned change, downstream reader, frozen control and
a test on an independent input. Use the same checkpoint in both directions
and repeat without the hive. These are open research questions for the
named specialties. Only the picture experiment has been run here.

| Front | Next intervention on the shared field |
| --- | --- |
| Escher and DaVinci | Change pose while preserving identity. Require a matching change to the description from pixels. |
| Chomsky and Genesis | Replace slot parsing with learned bindings. Swap modifier locations without changing word counts. |
| Mendel and Darwin | Grow and remove contacts at constant practice cost. Retest both directions and old examples. |
| Cajal and Einstein | Delay or cut the fourth axis. Measure signal arrival and retention after rest. |
| Gauss and BrownianMotion | Hide grass, swap backgrounds and inject noise. Compare against direct memory at equal damage. |
| Mozart and Turing | Compress the shared contacts. Preserve both the pictures and the addresses that distinguish them. |
| Aurora, Dreamscape and the hive | Use replay during sleep. Compare a pupil's chosen lessons with a different pupil's schedule. |
| Pandora and Oppenheimer | Move uncertainty into the field. Test whether a costly extra observation corrects an externally measured error. |

An apparent gain only on self-generated pictures leaves the question open.
Keep the direct memory and shuffled schools available for each new test.
