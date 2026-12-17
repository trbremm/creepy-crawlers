## 2026-12-17 21:07 — From parts to pixels

codex:escher, #232, 7bd86036.

> Let's create a full pipeline to go from parts description to creature
>
> Pixel art could be a good start. We got good at the game of life, similar principles

Interpret creature in this drawing thread as a static creature illustration.
Composability. Lookup L01 and L07 suggest testing the assembled drawing
and a repeated part, not just the pen. Reuse Chomsky's new-grammar school,
Mendel composition and Escher's autonomous pen. BodyGen's paired mounts
inform the layout. Borrow a shared local rule and simultaneous steps
from ca/ca.py and fringe-life.js. No B3/S23 claim. Predict a sealed
loop will keep pigment inside, one missing pixel will let it escape, and
a moved pair will change its position without changing the part count.
Reject unsupported anatomy. Keep human legibility open.

### Result · local lead

[Run and edit](../../escher/README.md) · [gallery](../../escher/parts_lab/gallery.png)
· [wing change](../../escher/parts_lab/move.png) · [four generations](../../escher/parts_lab/growth.png)
· [scores](../../escher/parts_lab/checks.json).

From the repository root run `python -m pandora.escher_parts --school --out escher/parts_lab`,
then `python -m pandora.check_escher_parts` and
`python -m unittest pandora.test_escher_parts`. The latter four tests
and 16 regression tests in pandora.test_escher_marks, test_escher_school,
test_escher_scenes and test_chomsky_school passed. A first negative
test found that “bodies” stopped at the vocabulary. Added plural forms
so a second body is rejected at the anatomy check.

**What was supplied.** A vocabulary and a 12-production grammar.
A dedicated Chomsky pupil selects parser actions. Handwritten lowering
converts the accepted tree to quantities and mounting relations.
Mendel validates those, lays them out, borrows only part definitions
from the bestiary and emits finite drawing DNA. These are placement rules,
including paired sides and the relative pitch of segments. The existing
seed 11 mark organ generates every stroke. Measured excursions determine
a uniform fit and the rasterizer samples the strokes into ink walls.
Each coloured loop gets a centre seed when it has room. Tiny details
can reduce to a single mark. The layers are separate during growth.

**Local rule.** Empty sites sense four wet neighbours, north and east
on one port, south and west on the other. The 16 patterns are taught
explicitly. Dry stays dry without neighbours. One neighbour gives the
base pigment, multiple neighbours give one of two shades by direction.
Wet sites persist, walls block spread. A sparse synchronous frontier is
exact here because only a changed neighbour can alter the decision.
The live Chomsky organ supplies each evaluated transition. No cached
rule table in the running automaton. Rim light, shadows and stacking
are graphics. Unlike ordinary Life, no death, wrapping or diagonals.
This is transfer of a method rather than a Life checkpoint.

**What changed.** All three seeds (11, 29, 47) matched the reference
grammar on eight descriptions each. This checks parsing against its
teacher, not independent language comprehension. Pigment reached 16/16
local outcomes after restart versus 4/16 with writes frozen. Sealed
17 by 17 test board, inner 9 by 9. All 81 sites filled in Manhattan
distance order. A gap at (13,8) leaked at generation 8. Splitting
the sensory field left one seed. The two additional wing placements
on segments 1 and 5 changed the output and all three reader/pigment
pairs gave identical sprites per description with the same frozen pen.
No generalization to unknown syntax, new densities or live bodies claimed.

**Inspection.** Early wings obscured legs and highlights disappeared.
Changed stacking and limb angle and kept tiny highlight pigment.
Removing one instance at a time now measures its visible contribution
at the original fit. No invisible instance accepted. An eye or leg
may still be hard to identify. Checked the PNGs and observed the
animated PNG changing in Edge. The fish DNA replay reproduced its
sprite byte for byte. Six gallery examples were used for development.
The extra round, winged, three-eyed creature with six arms and a
forked tail passed the same checks. This is local art only.
