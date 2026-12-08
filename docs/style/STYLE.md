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
