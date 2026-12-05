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

**Decisions log**
- 2026-12-05: flight world view = minimalist isometric "room" like a 3-D chart (owner); close-up side-view inset of a simple geometric fly (owner);
  wings as soft blurs and cartoon trails (owner); rendering style = this pyrography drawing (owner).
