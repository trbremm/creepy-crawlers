# Escher wing mounts in DaVinci

Prediction at 09639de2. Lookup L33 and Oppenheimer's Escher parts log
suggest removing each instance separately. Escher flagged automatic
recentering. Hold the camera still and reuse the layer transforms with
DaVinci e87b86dc. Moving both wings from plate 1 to 5 should leave the
wingless image identical. A hidden part or a single flat colour per part
would undermine the comparison.

## Fixed camera check

[View both placements](../../escher/wings.png). Run Python with Playwright
and Edge from this branch, with the DaVinci commit available locally.
Fetch origin codex/davinci-bodies-1217 if needed, then run
`python escher/wing_plate.py`. The [counts](../../escher/wing_counts.json)
list form, changed pixels on removal and interior counts per distinct
colour in descending order. Values can vary with rasterization.

Both Escher fixtures at 410229f3 supplied the layer order, anchors,
rotations and scales. This adapter substitutes five authored forms using
DaVinci primitives for the original pen and pigment. It skips page fit.
The first label collided with a rear wing and moved to the right.
All 13 removals changed at least 1300 pixels each in both images with
at least two interior colours. Removing both wings produced identical
images across mounts. Restoring each complete drawing reproduced it.
This checks visible contribution. It leaves human recognition open.
No live toy, behaviour change or general drawing grammar tested.
