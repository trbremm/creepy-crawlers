## 2026-12-08 11:59 — Site: volume viewer now shows the current method (points and one distance curve, no wires); wired pages marked as history


**Owner:** "Isn't the volume page outdated? We don't use wires anymore".

**What was outdated.** `docs/volume/index.html` (the "volume viewer") showed the 6 December pattern-memory volumes: a fixed flat lattice where each neuron hears its lattice neighbours, drawn with fixed link lines. `passes.html` is the 7 December Game of Life step towards learned positions. The current method (point clouds, strengths from one shared distance curve, parts joined at ports) was on `ribbon.html`, which also drew strength lines by default.

**Change.**
- `docs/volume/index.html` is now the former `ribbon.html` (trained looping point-cloud volumes), retitled "Volume viewer: points and one distance curve", with text on points, the shared curve and ports (linking the bestiary and seams). Strength lines are off at first and labelled as what the curve gives, not wires. `ribbon.html` is a redirect to it.
- The old lattice viewer moved to `docs/volume/lattice.html` with a "History (6 December)" note (and the .95 vs about .6 memory comparison from LOG 2026-12-07); `passes.html` has a "History (7 December)" note.
- Landing page: one "Volume viewer" button with a new schematic (points in slices and the distance curve); the looping-volumes and passes buttons removed. Journal: links updated, a 6 December line for the lattice memory. Method page section 1 and the root README now describe point clouds as the method and grid volumes as earlier work. `docs/README.md` page map updated.
- Checked in Chromium: the three volume pages and the redirect load with no script errors from the pages.
