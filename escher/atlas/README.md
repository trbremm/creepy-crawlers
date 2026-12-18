# Can a vein move a pattern?

Open docs/argiope/play.escher-wings.html#atlas locally. Choose Comet,
switch off colour, then bend and regrow. Look above the right wing's
middle notch. Switch to bend and hold. The line bends the same way
but the previous pattern now crosses the new boundary.

The gallery is captured directly from the browser canvas. Each image
uses the same body, positioned for its specimen. No reference images,
stamps, remote generation or LLM enter the printing loop.

| Print | What changes |
|---|---|
| [Bare](bare.png) | All the ink goes into the graph |
| [Bands](wave.png) | Distance from the border competes with distance from a focus |
| [Radial marks](grain.png) | Angle modulates the bands |
| [Ink](ink.png) | Two interacting fields grow for 400 steps |
| [Comet](comet.png) | Same mask as Ink with a display palette |
| [Bend](bend.png) | Right wing has one curved vein and recomputed fields |
| [Long waves](flow.png) | Different initial phase and 1,200 steps, a separate recipe |
| [Reed](reed.png) | Same 400-step rule on a recorded pupil print |
| [Motor cut](motor.png) | Left wing uses the silent motor recording |
| [Matched timing](timing.png) | Left uses the local hand on the same active turns |

## From a graph to a print

DaVinci's Comet paths come from the earlier pixel specimen. Six smoothing
passes keep the joints fixed. Sample the paths on a 608 by 832 lattice,
separate enclosed four-neighbour paper regions and ignore regions below
40 pixels. An approximate nearest-vein distance field gives each region
a focus, the centroid weighted by the sixth power of clearance. If that
point lies outside the region, use its deepest site. The radius is the
maximum clearance. The input is richer than the single area value in
the earlier Voronoi probe. This is a changed drawing method, not a
controlled comparison of learning.

Escher's studio takes the ratio of distance to the focus over the sum
of that distance and vein clearance. Radial and angular harmonics of
this coordinate seed two coupled scalar fields. The local numerical
update in escher/tide.mjs exchanges values across four neighbours
with reflecting vein boundaries. No motif is assigned by cell ID.
The field coefficients, frequencies, stylised colour map, paper,
mirroring, body and nib are supplied. The colour display combines
phase, simulated pigment, a wing-wide band, dark ink and seeded grain.

The fixed-area press retains the highest 60,032 samples on each Comet
wing. That equals four times 15,008 at twice the linear resolution.
Reed uses 55,872, four times its original full budget. Its pupil input
is a doubled 6,984-pixel half-budget recording. This is a second
printing pass at full budget. Colour adds pigment outside the mask.
Only the monochrome wing masks are ink matched. Body and labels are
separate. No aesthetic score, trained style or new brain is claimed.

## Controls

In the default 400-step run bend only the Comet path containing node
35 by up to 40 units toward the root. Preserve the two endpoints.
Simulated pigment changed at 68,501 sites in the two incident regions
and nowhere else. Holding the old field still versus recomputing it
gives 2,090 versus 20,080 changed binary pixels relative to the original.
Of these 95 versus 14,610 are inside both wings more than eight units
from both sets of veins. Mask changes can travel farther than the field
because the pressure threshold is shared across the wing. These are
counts of changed pixels, not independent samples or quality scores.

On Reed the first fixed nib used almost all available ink on vein edges.
At one-third size, no interior print sample reached three dark pixels
in a three by three block for any of the three area-pupil recordings.
Scaling the nib by the ink available per stroke pixel gave 721, 683
and 678 at seeds 11, 29 and 47. As above, a sample must be more than
eight units inside. This changes mark distribution. It does not settle
human readability.

Reed uses the prior calibrated Voice pupil recording from c46027ee2.
Against matched local timing the ink changed by 0, 9,958 and 2,916
pixels respectively. Seed 11 never asked for a review. For seed 47
one of eight active turns requested a review. Cutting its motor instead
changed 23,982 pixels. The comparison measures how a prior decision
propagates through a supplied renderer. It gives no evidence that
review makes a better drawing.

## Reproduce

From the repository root with Node and the project Python environment
with Playwright and Edge on Windows, run

```
node pandora/tide_test.mjs
python -m pandora ship build
python -m pandora.check_tide
```

Compare the first output with scores.json. The script checks budgets,
preserved stroke pixels, restoration and locality. The last command
operates the generated page offline at desktop and mobile widths,
compares measured mask changes, restores the first image and exports
the PNGs. Font rasterization and display colours may vary by platform.
The browser recomputes the fields and uses a small session cache.
