# Which detail deserves a cell?

[Try the offline school](../../docs/picture-noise/index.html). Choose **Follow the animal**.
Repeat the first view, then switch to new flicker. Watch the puppy's face
and the two counts. Each change grows two pupils from birth. The browser
uses its own seeded placements and local font. The recorded trials below
use the Python camera and report all four animals.

| Repeated view | Average two views | Penalize changes |
|---|---|---|
| ![Repeated](views/repeat-agreement.png) | ![Average](views/fresh-average.png) | ![Agreement](views/fresh-agreement.png) |

These are seed 11 drawings from the shared hypervolume. Each pupil can
divide 600 regions. The camera adds 360 high-contrast checks at positions
selected using training images only. In this example their polarity
predicts animal parity. The exam replaces checks with their mean gray.
Error outside the checks measures what other detail the brain lost.

## Replay

From the repository root with Python, Node and NumPy. The first command
only needs standard Python. Use fresh destinations for the schools.

~~~powershell
python -B -S -m pandora noise-report
python -B -m pandora shared-picture --pupil escher/noise/views/pupil.json --draw "Draw a puppy." --output puppy.png
python -B -m pandora shared-picture --pupil escher/noise/views/pupil.json --describe puppy.png
python -B -m unittest pandora.test_picture_noise
python -B -m pandora.picture_noise first-study
python -B -m pandora.noise_views paired-study
~~~

Practice also needs Playwright, Edge and Segoe UI Emoji. Both schools
check source hashes from the [shared study](../shared/README.md).
The puppy source is the public domain [WhitePuppy.gif](https://commons.wikimedia.org/wiki/File:WhitePuppy.gif)
by Orangemonster2k1. Other pictures use installed glyphs.

See the [predictions and results](../../log/2026-12-18/1134-puppy-noise.md).
Each numbered file holds the first study with its mask. The matching
number under views holds the second. The fresh pupil in views uses a
changed second look for growth only. The first study's pupil uses one
flickering view. Both use a designed growth rule, fixed vocabulary and
one pose per animal. The camera supplies the change. Whether the brain
can request a useful second observation by itself remains open.
