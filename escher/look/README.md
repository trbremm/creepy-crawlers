# Can another look pay for itself?

[Open the offline school](../../docs/picture-noise/index.html). Set **Checkers**
to **Puppy only** and **Right pupil** to **Ask for a look**. Start at
0.08. Change **Second look** to **Identical view**. Did the bill change?
Try the two ends of the price slider. This toy uses browser glyphs,
checkerboards and a local camera. The study uses stripes and three
different animal assignments.

| No extra views | Six random views | Six requested views |
|---|---|---|
| ![No look](none.png) | ![First shuffle](random0.png) | ![Selected](live.png) |

Seed 11, plain puppy, independent changes in stripe polarity. These are
the actual drawings from the saved comparison. The toy samples its own random schedule
for the left pupil when the right one asks for a look.

## Replay

~~~powershell
python -B -S -m pandora look-report
python -B -m unittest pandora.test_picture_look
python -B -m pandora shared-picture --pupil escher/look/pupil.json --draw "Draw a puppy." --output puppy.png
python -B -m pandora shared-picture --pupil escher/look/pupil.json --describe puppy.png
python -B -m pandora.picture_look new-camera-trials
~~~

Use a fresh destination and the [earlier environment and image sources](../noise/README.md).
The first command audits saved counts and costs with standard Python.
The school needs NumPy, Node, Playwright, Edge and Segoe UI Emoji.
Each numbered requests file records first-view digest, activity scores
and decisions before the camera can reply. Its companion file records
the placement, affected rows, regional divisions, errors and scores.

## Who chooses?

Mendel validates the ask arm. Each unsplit site senses the local color
range. Reverse pulses run through the same tissue used for reading.
At each receiver, activity above its own 24-picture average contributes
to a request. If mean positive excess exceeds the price, the volume emits
the picture index. The decision uses no words, masks or second images.
Pandora delivers replies at those indices. Controls replace the indices
explicitly. An omitted reply contributes no disagreement. Learning still
uses all 24 original views. The extra observations affect placement alone.

This is a designed sensory reflex before contact learning. The pupil
can compare an entire batch. It cannot yet learn from a wasted look.
The unit price is supplied in both the activation threshold and the
external loss. The conversion has no learned calibration. Runtime
uses the local brain with network connections disabled in the worker.
[See the evidence and limits](../../log/2026-12-18/1151-puppy-look.md).

During development the first browser comparison added checkers even
where the first picture was gray. Random timing won 18.38 to 19.70 on
that single puppy. The recorded Python experiment always keeps gray
regions gray. The toy now follows that convention on Puppy only.
