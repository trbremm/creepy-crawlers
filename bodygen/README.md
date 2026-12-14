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
