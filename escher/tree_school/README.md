# A little tree

![Original painting by trbremm](original.jpg)

**Original painting by trbremm**, creator of Creepy Crawlers. The artist
supplied [this unmodified JPEG](original.jpg) for the experiment and asked
for the original to be featured here. Its SHA-256 digest is recorded in
[first.json](first.json). The images below are the project's attempts.

## What happened before teaching

The request was “Paint a little tree.” The studio stopped at “little”.
Pandora's existing visual input accepted only 240 by 120 grayscale P5 frames.
There was no joint text and JPEG route to a live Escher. The separate local
translator suggested [a stem and a leaf](translator.png). Its recorded
[draft](intake.json) was rendered for comparison only. The pupils never
receive it or the earlier assisted painting.

![The existing eye reacts to a fitted grayscale photograph](first.png)

With a plain fit and white side margins the frozen contrast eye made 403
marks in 7,200 decisions. The long vertical lines show how readily it
responds to framing. This is a reaction to the photograph.

## What can the pupil remember on blank paper?

| One field before lessons | One field after lessons | Grayscale still in view |
|---|---|---|
| ![Before](recall-before.png) | ![Recall](recall.png) | ![Gray](gray.png) |

| Local majority control | 48 fields with position waves | Same fields with a moving spot |
|---|---|---|
| ![Vote](local-vote.png) | ![Waves](tiles.png) | ![Spot](spot.png) |

All examples show seed 11. Each cell of the enlarged 64 by 48 output is one
motor choice. A fixed scan presents position to the blank-paper pupils.
The 48-field version gives each 8 by 8 region its own plastic contacts.
For a position cue, one version receives cosine waves and another receives
a spot on its 5 by 5 receptors. These sensors and the scan are supplied.
Mendel validates the same Escher contrast genome for each pupil. Inside
the live volume, pressure passes through tissue, plastic contacts and
a second field to 13 competing motors. Each motor selects one pigment.
The teacher builds the paint box from visible training cells only. There
are no labels for sky, trunk, leaves or ground. The saved paint box, scan
and pupil addresses are external aids. Only the contacts learn.

The grayscale study still sees luminance at test time. Its pigment labels
are withheld. The blank recall studies see no photograph during replay.
Neither study teaches what the word “tree” means. One example cannot tell
us whether the pupil has separated subject, style and location.

## Repeat offline

Use Python, Playwright, Microsoft Edge and Node 22 from the repository root.
The default run repeats the observation and schools. The earlier local
language suggestion is a fixed control, with no model in training or replay.

~~~powershell
python -m pandora.escher_tree --out my-tree-school
python -m pandora.escher_tree --replay escher/tree_school/spot.json --out my-replay
~~~

Open `my-replay/replay.png`. The replay path reads a checkpoint and boots
a new isolated Node worker. It needs no JPEG, translator or browser session.
Use `--first` with the first command for the initial camera study alone.
See [school record](../../log/2026-12-18/0927-escher-first-unaided-tree-and-missing-pigment.md),
[whole field](score.json), [waves](tiles-score.json), [spot](spot-score.json),
[second wave mask](tiles-fresh-score.json) and [second spot mask](spot-fresh-score.json).

## The comparison that matters

With a moving spot the pupils matched an average of 281 of 608 hidden
pigments, up from 209 with position waves. On another mask they matched
279 of 624, up from 194. A simple reference that can still consult the
training cells copied the nearest visible pigment and got 347 and 357.
The pupil preserved some colour layout. The trunk is still hard to find.
These are memory studies on one photograph. A new tree drawn from a
sentence remains an open challenge.

Run `python -m unittest pandora.test_escher_tree` for the nearest-colour
comparison, the missing sensor check and byte-for-byte checkpoint replay.

[Next lesson: which thin marks survive?](../fine/README.md)
