# A brain that makes room for detail

[Open the offline toy](../../docs/picture-growth/index.html). Click **Start at birth**.
Give a clear lesson, a blurry lesson, reopen memory, give another blurry
lesson, then a clear one. The buttons change what the pupil sees. The
pupil decides which regions divide or rejoin. The second panel shows the
actual mesh, including cells used for the other animals. Each lesson has
24 pictures. Your browser's font can change the examples.

| After clear experience | After two blurry rounds | Clear experience returns |
| --- | --- | --- |
| ![First drawing](puppy-0.png) | ![Fewer cells](puppy-2.png) | ![Regrowth](puppy-3.png) |
| 36,540 sites | 14,400 sites | 36,540 sites |

## Repeat offline

From the repository root with Python 3.13, NumPy and Node 22.17 or
compatible. The first two commands only need the genome, saved state and
project runtime. Use fresh destinations.

~~~powershell
python -B -m pandora shared-picture --pupil escher/development/pupil.json --draw "Draw a puppy in a blue frame with a dot on the right." --output blue.png
python -B -m pandora shared-picture --pupil escher/development/pupil.json --describe blue.png
~~~

For practice, add Playwright, Edge and Segoe UI Emoji. No language model
or remote service is involved. The laboratory uses the same
[public-domain puppy](https://commons.wikimedia.org/wiki/File:WhitePuppy.gif)
by Orangemonster2k1 and installed glyphs as the [fixed study](../shared/README.md).

~~~powershell
python -B -m pandora picture-growth first --lessons clear blurry
python -B -m pandora picture-growth next --resume first/pupil.json --lessons blurry clear
python -B -m pandora.picture_growth full-study
python -B -m unittest pandora.test_picture_growth pandora.test_shared_picture
~~~

Inspect history.json for decisions, pupil.json for inherited rules and
current anatomy, and exam.json for the independent pictures. The full
study checks the original input hashes and repeats the controls. To
rebuild both browser bundles run `python -B -m pandora.shared_browser`.

## What the genome supplies

Mendel validates a founder with two spatial scales. A division replaces
one column of nine sites with four columns of nine. Each column spans
three color channels and three depths, with 48 plastic contacts on its
input face. The graph rebuilds lateral bonds between touching cells.
Its spacing is irregular, with one bond per adjacent pair rather than
a calibrated physical model of contact area.

The scanner supplies a fixed 80 by 80 image. The treatment has no access
to lesson names. For each 2 by 2 patch, the tissue remembers the largest
within-channel range seen in the current round. Above 0.12 it divides.
Below 0.04 for two consecutive rounds it considers rejoining. One
contact differing by more than 0.025 from the sibling mean vetoes that
merge. Children inherit the parent vector. Merging keeps the mean and
discards the differences. Surviving contacts continue practising after
each change. A cold restart keeps the region map, age, quiet clocks and
the single weight bank.

A small site averages its input patch. On output, that value fills the
patch. One learned set of contacts still drives both directions through
the four-dimensional spring graph. The old grammar and numerical solver
are supplied. The external school chooses the pictures. No stored answer
or language model picks the pigment or caption tokens.

## What to challenge

The [results](../../log/2026-12-18/1121-puppy-development.md) include
matched placement, fixed small and full brains, and a pupil that never
retires cells. In the [rare example](rare/rare.json) the puppy disappears
from practice. Compare [protected](rare/adaptive.png) with
[unprotected](rare/unprotected.png) and [random survival](rare/random.json).

This is a fixed, designed growth rule with two resolutions. Development
occurs at experience boundaries. A request to draw or describe alone
leaves the brain unchanged. The drawing task still has one pose per
animal, so its earlier reliance on the puppy's background remains an
open problem. Count live sites separately from the fixed camera,
temporary allocations and process memory.
