## 2026-12-08 13:54 — Site: the periodic table becomes the parts shelves


**Owner (thread):** "replacing the periodic table by shelves with minimalist illustrations of the volumes and small descriptions over them like price cards in shelves". Not a run; a site change.

**Change.**
- `docs/catalog/index.html` is now **the parts shelves**: four shelf units (body and legs; senses and steering; tentacle; older stock with its own ports) plus an "on order" spot for the multiplier (school running, LOG 13:20). 21 parts, 72 seeds.
  - Every seed is drawn from its learned places: a slice is its 16 points (r, th, z) seen along the body; field slices are hollow rings at even angles; loops (wrap adder, seamed loop, eye ring) are slices closed in a ring; trees repeat the node motif (rho, phi), smaller towards the leaves, with twisted branches drawn mirrored. The tentacle parts are small dense nets, drawn as a dashed "net" box (the touch sender's ring at its learned angles; the bend receiver reads a clean field ring). Seeds that miss their bar are faded.
  - Each part has a price card: name, kind, what it does, key numbers with seed counts, "ready k of n" with pips, the script, and the price = learned numbers in one copy (cell 73, bearing 106, steer and ribbon adders 122, OR tree node 54, twist node 71, tentacle bend 632, touch 1,072, TM tick 1,159, tape 707, head 1,352).
- `docs/catalog/build.py` (new): reads `library/parts/*.pt|json`, `ribbon/runs/`, `ribbon/tree/runs/`, `tm/runs/` and writes `docs/catalog/shelf_points.js` (25 KB). Ready flags for library parts come from their `.json`; for older parts from PARTS.md and the log (adder/subtractor s2, s3; twist tree s2, s5–s8 per LOG 05:45; tape v3 s1, s3; head v3 s1).
- The old page moved to `docs/catalog/table.html` with a "History (until 8 December)" note; it keeps the older units and the reactions/rules. Links in lab, method, bestiary and docs/README.md updated. Landing button: a shelf schematic. Journal line added.
- Spheres are not shelved (their points are fixed by the sphere: nothing learned to draw); said on the page.

**Checked** in Chromium at 1440, 1280 and 390 px wide, light and dark: no script errors, no sideways scroll.

**Not checked / possible errors.** Card numbers were copied by hand from the part JSONs and the log; the bearing key `N8_b1` is a ring of N = 8 eyes with nb = 1 light (checked in `vision/bearing.py` on the vision branch).

**Next.** Re-run `python docs/catalog/build.py` and add a card when a new part is shelved (the multiplier first).
