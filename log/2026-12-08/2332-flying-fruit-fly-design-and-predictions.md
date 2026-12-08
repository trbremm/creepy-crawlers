## 2026-12-08 23:32 — Flying fruit fly: design and predictions


Owner (thread "Build a flying fruit fly", 12-08 23:30): a flying fruit fly composed from our own parts (wings, compound eyes, halteres), not the connectome.
Owner, same evening: "mini skill schools that compound".

**Design: one small skill, many copies.** The flight world is `walk/flight.py` (stroke-averaged wing forces, fruit-fly constants, hand
hover controller works: milestone 1, 12-05). Its hand controller is a cascade of differences: desired tilt = gain x (where to go) - gain x
(velocity); torque = (desired tilt - tilt) - gain x (rotation rate). Written in the body's own frame, every term is a 2-D arrow in the
horizontal plane, which is exactly what the field port carries. So the fly's brain is a board of copies of ONE new trained part:

- **School 1, the arrow adder `sum`** (`fly/sumcell.py`): cell [F(a), P, F(b)], output the whole arrow of slice 1 = a + b, one tick late.
  Density-averaged links, schooled at ½x-3x with jitter 0.05 (owner rule). Generic: nothing about flight in it. A difference is the same
  part with a **half-turn seam** on the second join (b -> -b), the operation the ribbon loops already use.
- **Senses (hand-written physics, as the bug's eyes are):** compound eye = a ring of 12 ommatidia round the head (the shelf's mirror-paired
  bearing eye reads it, `vision/runs/chi_mirpair_s*`, ready at N 8-32); a second ring in the sagittal plane gives the fruit's elevation;
  halteres = body rotation rate as an arrow (pitch rate, -roll rate) = the rate of the tilt arrow; ocelli = tilt arrow (body up axis in
  the heading frame); ventral optic flow = horizontal velocity arrow; vertical flow = climb rate.
- **Board (5 copies of `sum`, seams where a difference is needed):**
  lean = sum(eye, half(flow)); level = sum(lean, half(tilt)); steady = sum(level, half(halteres)) -> wing hinge (pitch: mean stroke
  position, roll: left/right stroke amplitude); climb = sum(elevation eye, half(climb rate)) -> stroke amplitude; turn = sum(eye y,
  half(yaw rate)) -> yaw. The fast haltere path joins last (1 port tick from wings), the slow eye path first: as in the real fly.
- Gains between parts are wiring gains (scalars on the sensor writes), hand-set from the hand controller's gains, listed in the code.
- Brain tick = 1 ms (2 physics steps); every port join costs one tick.

**Compounding:** School 2 (only if needed) tunes the wiring gains in closed flight with the parts frozen (a few scalars, ES), so a flight
skill is built from the shelf part instead of training a flight network.

**Task:** a room 0.5 m, fruit appears at random places (height 5-40 cm); fly reaches it (within 2 cm), eats it, the next appears. Score:
fruit per 20 s, crashes (floor contact or tilt > 80 deg), compared with (a) the hand controller with perfect senses and (b) the same board
with exact sums (ideal adder), so losses split into "part precision" and "board design".

**Predictions (before running):**
1. The sum cell learns a + b to RMSE <= 0.06 at 1x-3x in 3/3 seeds (it is linear, the easiest cell yet); ½x worse (0.1-0.15), as for other averaged cells.
2. The board with exact sums flies and eats within 30% of the hand controller (the extra 1-ms ticks and the saturating eye are the cost).
3. With trained sums it eats >= 70% of the exact-sum board in 3/3 seeds at 1x; at 2x-3x similar; at ½x it crashes in at least some worlds.
4. Risk: the ~4-tick eye path plus leak may make attitude oscillate; if so the fast haltere path should still prevent crashes (hover holds) while approach overshoots (orbits round fruit).
