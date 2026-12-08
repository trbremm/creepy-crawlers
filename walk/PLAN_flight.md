# Plan: flight (started 12-05; fruit fly flying 12-09, see `fly/` and log 2026-12-09 00:03)

Owner, 2026-12-05: "Now on flying: how far could we go in simulating aerodynamics without it becoming too much?" → "Yes but as a plan for later".
Context: the "towards a fruit fly" idea (LOG 2026-12-05). The aim is the lessons (cognitive and motor units that are shared, local, visible),
not an aerodynamics engine.

## 1. Physics: how much
| level | what | use |
|---|---|---|
| 1 | **stroke-averaged quasi-steady forces**: each wingbeat reduced to average lift, drag and torque from a few wing settings | **start here** |
| 2 | blade elements within each stroke (wing in strips, forces through the stroke) | later, if wingbeat detail matters |
| 3 | unsteady extras (rotation at stroke reversal, wake capture, added mass) | small refinements |
| 4 | full CFD | no |

- Force coefficients from the robotic-fly measurements of Dickinson's group (1999): lift and drag as smooth functions of angle of attack
  (CL ≈ 0.225 + 1.58 sin(2.13α − 7.2°), CD ≈ 1.92 − 1.55 cos(2.04α − 9.82°), α in degrees). Check the formulas against the source before use.
- Alternative: MuJoCo's built-in fluid model (ellipsoid drag, lift, added mass), if the browser and laptop should share one model.
- Fly-like constants (body mass, wing length, wingbeat ~200 Hz). Stroke-averaging means the body simulates at a normal time step, not 1/20 of a wingbeat.

## 2. World and body
- **Owner's choice (2026-12-05): 3-D from the start, shown as a minimalist isometric "room"**: a diagonal view of a floor and two back walls, like a
  3-D chart (`walk/results/flight_room_mockup.png`). The flier in ink; its path's faint shadows on the floor and both walls, and a drop line to the
  floor, so height, side-to-side and front-to-back can all be read from one view. Orthographic projection, light grid, paper colours as on the page.
- **Rendering style: the owner's own pyrography drawing** (burnt sepia on pale wood); source and decisions in `docs/style/STYLE.md`.
- Keep the motions simple at first (hover in place) even though the world is 3-D; roll, yaw and turning come with the later schools.
- **Close-up inset** (owner, 2026-12-05): a small corner panel with a side view of a simple geometric fly (ellipse body, head, haltere, legs), mockup
  `walk/results/flight_room_inset_mockup.png`. Wings drawn **stylised, as soft cute blurs and cartoon trails** (owner: "just blurs or something cute";
  "by blur I also mean trails, like a hand animated cartoon"): a few fading after-images of the wing along its sweep plus arc-shaped speed strokes
  (smear frames, as in hand-drawn animation); their spread and
  tilt quietly show the brain's current settings (stroke width, angle of attack, stroke plane) and the body's pitch. Idealised from the settings,
  since the physics averages over each wingbeat. Cheap: a few shapes per frame.
- (Earlier draft: a 2-D side view first. Replaced by the owner's choice.)
- Body: a rigid body with two wings. Wing settings per wing per beat: stroke amplitude, mean angle of attack, stroke-plane tilt, frequency.
  Steering = left/right asymmetry (as with the spinning legs).
- Gusts and wind (from the busy world) as disturbances.

## 3. Senses
- **Halteres** (the fly's gyroscopes, its inner ear): body rotation rates; built as push-pull pairs (lesson from the orientation school).
- Height / ground nearness (optic-flow-like), airspeed, gravity direction.
- Later: motion vision (neighbouring-facet coincidence, the "now × then" cell already used by the tape and the comparator); looming.

## 4. Controller design (from the project's lessons)
- One shared wing rule, two copies (left/right mirror halves) joined by a link (the commissure gained 6 of 6).
- Fast feedback loop for stability (flies are unstable in pitch): a small recurrent volume, settles every step.
- Read-outs not tied to positions; push-pull sensor pairs; easy first.

## 5. Schools (isolated, graded, easy first; predictions to be written before each run)
1. **Hover:** stay at a height without drifting (start already near hover; gusts added later).
2. **Hold height against gusts.**
3. **Fly forward at a commanded speed** (links to the speed school).
4. **Turn to a commanded heading** (3-D).
5. **Land** on a surface (slow down, flare).
6. **Escape a looming object** (links to flee).
Then transplant into the creature: walk, take off, fly, land.

## 6. Checks before any long run (lessons from the spine and speed schools)
- A **hand-written controller** must be able to hover and fly in the world first (if not, the world is wrong, not the learner).
- Physics sanity: hover power and wingbeat settings in a plausible range; a passive body falls and tumbles as expected.
- Watch for loopholes (orbiting, "do nothing"): score with energy / cost of transport (linear in work done).

## 7. Cost estimate
Stage A level 1: numpy/torch, cheap; ES runs of the usual size (3 seeds, ~1–2 h on the CPU). Stage B with vision: GPU worthwhile.

## Open questions for the owner when this starts
- ~~Side view first, or straight to 3-D?~~ 3-D, isometric room view (owner, 2026-12-05).
- Fly-like scale and constants, or a larger, slower "dragonfly" for easier control?
- Browser version from the start (MuJoCo shared model) or laptop first?
