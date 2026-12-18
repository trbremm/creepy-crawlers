# Comet through the rendering genome

[Open the studio](../../docs/argiope/play.escher-wings.html#butterfly) in a checkout.
In One wing, three controls, change the right wing. Both sides start with
the same frozen Escher contacts and the same drawing from
[specimens.json](../wings/specimens.json). The left wing is mirrored.

![Three independent comparisons](compare.png)

| Control | Lower | Reference | Higher |
| --- | --- | --- | --- |
| Contour | [0](contour.png) | [1](base.png) | [2](jagged.png) |
| Material | [0.55](light.png) | [1](base.png) | [1.55](material.png) |
| Texture | [0](texture.png) | [1](base.png) | [1.6](grain.png) |

DaVinci connects adjacent ink centers. It skips diagonal shortcuts around
corners. Each maximal run ends at a junction or endpoint. Degree-two
cycles get a deterministic starting site. Comet supplied 130 centers,
148 edges, 58 runs and 40 anchors. This topology is an interpretation
of binary ink. There is no recovered temporal order across separate runs.

The [plate](plate.json) contains the ordered recipes and sampled inputs.
For each axis of a run the contour input is a vertex's departure from
the midpoint of its neighbours. Only interior points have a contour
address. A second stream concatenates four nib samples per edge in
graph traversal order (0.40, 0.80, 0.80, 0.40). The original binary image
has no pressure measurements. The gain for material affects the mean
of that stream. Texture affects pressure differences spanning four
samples or fewer. Coarser contrasts stay fixed. Width is sixteen times
pressure in canvas units. Color washes follow the resulting face
geometry. The body, paper, palette and mount are supplied display choices.

[Scores](scores.json) compare the three existing checkpoints (11, 29,
47) with an independent NumPy reconstruction at every site. A second
check decomposes actual outputs to verify unchanged bands, coordinates
and anchors. The browser uses seed 11, checks the entire left half and
compares its numeric arrays to [reference.json](reference.json). The
gallery uses identical crops of the right wing. No retraining.

## Swap the regional settings

[Bold above](split.png) and [Bold below](swap.png) exchange the same two
recipes. Compare [upper alone](upper.png) and [lower alone](lower.png).
DaVinci assigns each whole graph run to the landmark with the smallest
total edge distance. Upper (15,0), lower (6,18) and root (0,9) are supplied
grid positions. This is a geometric partition. The root keeps the original
156 pressure samples. The other regions have 212 and 224 samples.

In contour, material, texture order, bold uses (0,1.65,0) and fine uses
(1.85,0.7,1.35). Pressure is decomposed independently within each region.
The four regional settings use the frozen seed 11 browser pupil. Compare
against the NumPy reference and test that single changes compose.
Regenerate the regional inputs with
`python -m pandora.wing_regions escher/butterfly` before rebuilding the site.

## Offline replay

Use the repository root with Python, NumPy and Node. For browser replay
use the site's build dependencies and Playwright.

    python -m pandora.wing_genome fresh-comet
    python -m pandora ship build
    python -m pandora.check_wing_genome

The first command regenerates the JSON evidence in a fresh directory.
The site reads the committed plate. The last command checks both widths
and exports the studio's canvases and close-ups into this directory.
