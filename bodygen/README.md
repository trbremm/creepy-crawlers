# Grown bodies

[Toy](../docs/bodygen/index.html) · [Predictions](../log/2026-12-13/2219-procedural-bodies-from-the-genome-what-a-typed.md) · [Results](../log/2026-12-13/2259-procedural-bodies-the-sign-is-the-port-s.md)

A body is grown from the description its brain comes from: a [body card](../autobrain/bodies/) (senses, actions, needs) plus a shape block in `shapes/` (the lengths the card does not hold). Nothing is trained here.

| File | What it does |
|---|---|
| `docs/bodygen/grow.js` | `grow(card, shape)` → plan: pieces, joints, legs, a mount for every element of every port. `match(body ports, brain ports)` lists every mismatch. `waterBody`, `walker`: the plan as the water solver's body or the crawler. |
| `docs/bodygen/brain.js` | The shelf fish brain built as long as the spine, and the birth probe (`probe`, `calibrate`): swim with steer held at +1 and −1, read turn per second and bend per metre. |
| `docs/bodygen/draw.js` | One renderer for any plan, in the pyrography kit. |
| `check.cjs` | Grown fish and pillbug equal the hand bodies; mismatched brains are refused. Runs in `repo-checks`. |
| `experiment.cjs`, `run.sh` | 25 grown fish, six ways to set the steer gain, mirrored builds. `results/effect.json`. |
| `build_page.py` | Writes `docs/bodygen/runtime.js` (shelf parts in JS, the two genomes, the result summary). Rerun after changing any of them. |

## What it found (25 bodies × 3 mixes × 8 worlds)

The size of a muscle port's effect is forgiven by the closed loop (typed gain −6% against the best; a birth trial +8% over typed). Its sign is not (mirrored build: 0.3 food a day against 36; the trial reads the sign 25 of 25). A shape rule from intuition went the wrong way on long bodies.

## Coupling a compiled board

A brain is anything with `ports` (the card's `senses` and `actions`) and `step(eye) → bends`. Check `match(plan.ports, brain.ports)` first. The compiled fish board (`volumes/held/fish_twowant2.json`, compiler thread) can take `GenomeBrain`'s place once a browser kernel runs it.

## Scaffolds that remain

The joint glue (`bend = amp·y − gain·s`), the outside observer of the birth trial, the hand fish's turn rate as the reference effect, typed shape numbers, and a brain assembled by `water.js` instead of the compiled board.

## DaVinci

Load cards.js, grow.js, draw.js and davinci.js from docs/bodygen with the Pyro kit.
The cards come from the same JSON files as the original checks. Run
`python bodygen/build_page.py` after changing those, then
`python pillbug/build.py --offline` to refresh the bundled garden.

```js
const genome = DaVinci.fish(DaVinciCards.fish, { segments: 8, spine: { piece_length: 0.35 } });
const plan = DaVinci.build(genome);
const body = BodyGen.waterBody(plan, WATER);
// In the frame loop, project maps world coordinates to pixels with y pointing up in the world.
DaVinci.drawFish(kit, body, project, { scale: pixelsPerUnit, eyes: true });
```

The pond keeps eight bends. The lab starts at twelve. The garden uses
`DaVinci.build(DaVinciCards.pillbug)` for the walker and shell marks.
The walker still assumes unit legs and its controller expects seven pairs.
The garden supplies curl, lift, shell outline and shading. Run
`node bodygen/davinci.cjs` to check the projection and shell.

In the body lab select Drawing → Leonardo · pen study. The ink follows the
pose in a body-centred view. The pond fish and overhead garden also offer
pen outlines. Pyrography remains the default. The plate studies are
[fish](results/leonardo/fish.png) and [pillbug](results/leonardo/pillbug.png).

## Routing a toy through Pandora and DaVinci

Run `python -m pandora.toy_views` for the inventory. The site builder calls
`pandora.toy_views.plan` and puts the result in `CC_PAGES.views`. Run
`python docs/tools/site.py build` and `python docs/tools/site.py check`.
This happens offline. No model or Pandora service connects to a living brain.

- **Plan.** Fish and pillbug take the card and shape route. Body lab, pond,
  garden and Joint carry local controls so the drawing stays with the toy.
  Only the fish in the multi-animal pond and the overhead view in the garden
  use these choices. See the [fish](results/facets/fish.png) and
  [pillbug](results/facets/pillbug.png).
- **Kit.** Existing toys keep their own geometry. Use `Pyro.kit(ctx)` and
  draw with its ball, tube and leg methods. The shell switches drawing
  techniques on the next frame. It keeps graph coordinates and original
  data washes. Code drawing directly to a context can still retain its own style.
- **Canvas.** A limited adapter changes full discs to polygonal or pen
  contours on the visible page canvases. It restores native methods on
  return to Original. Partial arcs retain their angle. The antenna and
  tentacle views also pass their geometry to the selected kit.
- **Godot.** The web export gives the embedded fly's centre to
  `fly-view.js`. An input-transparent overlay draws the alternate fly.
  The original remains available in standalone Godot and as the default.
  Keep the bridge script alongside the export when following
  [the export instructions](../volumes/GODOT.md).

On pages that draw only after interaction, listen for `davinci-redraw`
and redraw a snapshot. Avoid restarting, sampling a receiver, training or
advancing the clock. A lab can retain drawing arguments. A live toy owns
its loop. Recipe pages are routed before their HTML exists, so Pandora
can preview a new slug. If adding a new body, test its adapter against
the existing geometry before listing it in BODIES.

### Checks

Run `python -m unittest pandora.test_toy_views`, `node bodygen/davinci.cjs`,
`node bodygen/check.cjs` and `python pandora/check_toy_views.py`.
The last command needs Playwright and local Chrome. Pass paths such as
`bodygen/ pillbug/ godot-fly/` to narrow the browser run.
[Browser evidence](results/facets/browser.jsonl) records draw calls observed
at 390 px. Counts vary with paint timing. A positive count establishes
that code ran. It does not show how much of a scene changed. The default
kit bypasses the alternate painter, so its counter normally stays zero.
