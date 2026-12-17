# Visual style: source and decisions

**Source.** The rendering style of this project comes from the owner's own artwork: a pyrography drawing (burnt into a wooden board) of a
spider on its web with a moth caught in a corner, made by the owner and signed with the owner's monogram (bottom left).
File: [`owner_pyrography_spider_and_moth.jpg`](owner_pyrography_spider_and_moth.jpg) (photo of the board, added 2026-12-05 at the owner's request,
to document the authorial approach and that the style was not taken from other artists).

**What is taken from it**
- Pale wood as the ground (warm cream to tan, faint grain, slightly darker towards the edges).
- Burnt sepia lines that vary in weight, slightly wobbly as from a hand-held burner, with darker dots where strokes end or meet.
- Legs as outlined tubes (two close lines), joints as small dark knots.
- Shading by stippling (fine burnt dots, denser on the shadow side) and short hatching.
- Thin, slightly curved threads (the web), used for grids and room edges.
- Soft burnt smudges for fast or blurred things (the moth's wings), used for wings in motion, with fading trails like hand-drawn animation smears.

**Where it is used**
- The critters page (`walk/web/`, published copy `docs/critters/`): "sepia ink on cream paper, like a pyrography board or pen drawing".
- The flight world (`walk/flight.py`, `show`): the isometric room drawn with web-like threads, the flight path burnt in with a soft halo,
  stippled shadows on floor and walls, and the close-up fly with a stippled body and smudged wing trails.

**The shared kit (2026-12-09).** `pyro.js` holds the style as one drawing module for every toy (owner: "All toys should have my drawing style"):
`Pyro.kit(ctx)` gives `ground` (the board: wood, grain, a knot, cached per size), `line`/`seg`/`curve` (burnt, wobbling, dots at the ends), `circle`, `ball` (pale fill,
stippled shadow side, wobbly outline), `stipple`/`stippleRect`, `hatch`, `tube`/`leg` (two close lines, knots at the joints, stippled shadow side), `knot`, `thread`/`grid` (the web),
`smudge` (soft burn for speed and glow), `trail` (fading), `arrow`, `label` (burnt italic), `wash`, `plate`. Colours: `Pyro.ink(a)` and soft tints `Pyro.tint(name, a)`.
Seeds fix the wobble per thing so drawings do not boil. `pyro.css` has the page colours and `.pyro-plate` for SVG schematics; `svg.pyro` gets the burner's wobble filter.
In use on: critters and tentacle (their own older copies of the same drawing), fly, arena, Turing machine, vision, tentacle skin, shelves bench and parts,
lab, schools, volume viewer, seams and history pages, bestiary schematics, landing-page buttons.

**Decisions log**
- 2026-12-05: flight world view = minimalist isometric "room" like a 3-D chart (owner); close-up side-view inset of a simple geometric fly (owner);
  wings as soft blurs and cartoon trails (owner); rendering style = this pyrography drawing (owner).
- 2026-12-09: every toy on the site in this style, through one shared kit (`pyro.js`, `pyro.css`) (owner: "All toys should have my drawing style").

## Ink drawings (owner's sketchbooks, 2026-12-09)

The owner showed about 30 of their pen, ink and pencil drawings as a reference. **They are not in the repo and must not be**: no copies, crops, traces or textures from them (owner's rule).
What follows is what was read from them, written down so that it can be drawn by code. The one exception is the owner's **critters doodle page**
([`owner_critters_doodle.jpg`](owner_critters_doodle.jpg), added at the owner's request): a notebook page of a centipede, scorpion, flies, beetles, an ant and a mosquito, all drawn from memory. It is the reference for how our creatures should be inked.

**Line**
- Black (here burnt sepia) ink line, never ruled. Contours are *nervous*: the pen goes back over a shape two or three times, each pass a little off (`P.nervous`).
- Lines break and restart; the gaps let the paper breathe. Long hatching strokes are slightly curved.
- Line weight carries form: the shadow side and the ground contact are heavier.

**Dark masses**
- Dark is built from hatching, never from a flat fill: parallel strokes first, then a second layer across them where it is darkest (`P.hatchPoly`, `cross`).
- The darkest masses (soil in a grave, a beetle's shell, a bat's body) go almost solid black from layered, scribbled hatching; a rim of light is left as bare paper.
- Hatching follows the form where it can (around a segmented abdomen, down a soil face), and is denser away from the light (upper left).

**Texture**
- Scribbled loops for foliage, soil crumbs, nests, fur and flower heads (`P.scribble`).
- Crumbling edges: things break into fragments at their borders (eggshell, soil, a page torn into bits). A floating island sheds crumbs.
- Stippling for soft shade and grain.

**Creatures** (the doodle page; also a fly ridden by a little winged man and a rhinoceros beetle on a skull)
- Bodies are dense, scribbled black masses, segmented by gaps in the scribble, with a highlight left as paper.
- Legs are thin, spiky and jointed, with small barbs; they splay out wide. Antennae and feelers are single fast strokes.
- Wings are loose outlines with a few veins, transparent: what is behind shows through.
- A scribbled cast shadow anchors a creature to the ground.

**Colour**
- Mostly monochrome. Colour comes as a sparse spot (a red apple, yellow flowers, a ladybird) or as soft coloured pencil on an animal; the rest stays ink on paper.

**Surreal touches** (for platforms, levels and props)
- Familiar things in impossible arrangements: a man pulling a giant face like a balloon, owls living inside a head, an apple with a mouth, an egg hatching a falling man, a person resting under a grave lid.
- Radial speed lines for a sudden event. Small framed panels for a sequence.

## The vivarium and the aquarium (owner, 2026-12-09)

The owner's painting of a floating island (a chunk of land with a wind-blown yellow tree, dark soil underneath, roots and crumbs falling into a brushed blue sky) sets the look of the toys' worlds, but seen from an **isometric angle** that the reader can **turn**:
the land toys are a vivarium, the water toy an aquarium, each a small floating universe. `vivarium.js` draws it with the kit: the brushed sky, the chunk's underside hatched in layers (darker with depth and away from the light),
the rings' front halves as broken strata lines, hanging roots, falling crumbs, a waterfall that frays into spray before it lands, islets drifting round (one upside down), and the tree on its own rock tied to the island by roots. The painting itself is not in the repo either.

## DaVinci drawing choices

Keep pyrography as the starting style. Leonardo adds fine contours and pen hatching.
Faceted uses flat, angular segments, a dark underside and a narrow highlight.
Two adjacent pieces share a cross section computed from the neighbouring joint centres.
The lab adds an illustrated setting and a body-centred camera. Eyes and decorative
feelers in that portrait are illustrative. The pen study shows the measured mounts.

The [view guide](../../bodygen/README.md) explains how Pandora connects a page to
DaVinci. See the [three views of a pose](../../bodygen/results/facets/three.png).
