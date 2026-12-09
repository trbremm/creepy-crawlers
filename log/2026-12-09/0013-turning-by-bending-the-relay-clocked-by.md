## 2026-12-09 00:13 — Turning by bending: the relay clocked by distance (design, probes, predictions)


Owner (thread, 2026-12-09 00:05): "Long animals turn like a tank instead of using their flexibility."

**Where turning happens now.** The library bug (`library/compose.py`, the toy's Library / Seeing / Volume bugs and the arena) drives
`walk/milli.py` with no bend command: the body is stiff, the steer goes down the cord to the legs, and the legs stride harder on one side.
On a long body that is a tank turn (whole body pivots, the tail slides sideways). Only the critters toy's hand "Millipede" bends (hand
follow-the-leader rule in `walk/web/sim.js`).

**Design (no new training first).** Steer bends the head joint (bend = -G steer BMAX, G 1). The bend travels down the body as the body
walks: the shelf relay chain (pieces of 4 slices joined by field slices) is **clocked by distance**, one relay tick per SEG / 5 of forward
travel (odometer from the forward speed sense), so joint k reads the slot whose measured lag is 5k relay ticks = k segments of travel.
A stopped bug keeps its shape. Hand-written: odometer, head gain, joint servo. Legs hear no steer (`leg_steer` 0 in the spec, new option in
`compose.Brain`) or still steer (LEGS=1). Code: `library/bendsteer.py`.

Arms: tank (the bug as it is), arc (every joint bends with the head at once: control for the distance clock), hand (the toy Millipede's
follow-the-leader rule), follow (relay clocked by distance).

**Probe (bug A, 12 segments, steer 0.5 held 8 s after 4 s straight, seed 7; sideways = share of segment-centre motion across its own
axis in 0.5 s windows; tail off path = distance of the tail centre from the head's path):**

| arm | radius | sideways | tail off path |
|---|---|---|---|
| tank (legs steer) | 10.2 / 10.7 m | 0.205 / 0.196 | 1.51 / 1.46 m |
| hand rule, legs straight | 3.3 / 3.3 | 0.123 / 0.118 | 0.57 / 0.59 |
| follow, relay_avg_s3 | 2.1 / 2.2 | 0.172 / 0.167 | 0.79 / 0.91 |
| follow, relay_avg_s2 | 3.6 / 3.3 | 0.127 / 0.126 | 0.59 / 0.57 |
| follow, relay_s1 (old summed) | 3.1 / 3.3 | 0.133 / 0.122 | 0.57 / 0.58 |

**Problem found: the shelf relays drift when they must hold a value for long over many slices.** Hold test (values 0, ±0.3, ±0.6,
±0.9 held 150 relay ticks, 12 / 24 joints, pieces of 4): mean |error| relay_s1 0.05 / 0.10; relay_avg_s3 (on the shelf) 0.18 / 0.23 and
it overshoots (-0.6 in -> -0.87 at the tail), which coils the body (radius 2.1 m instead of 3.3); relay_avg_s2 0.16 / 0.19; the
dens_norm parts 0.17-0.47. The relay school's line holds values 8-60 ticks on 12 slices; the bend cord holds them for hundreds of ticks
on 50-120 slices.

**Next: a mini school, "bend cord".** Stand on the shelf: start from the averaged relays (s1-s3) and fine-tune on what the bend cord
needs: pieces of 4 joined every 4 slices, 24-60 slices, values held 20-200 ticks, averaged links at mixed density (½×-3×, jitter
0.05). Bar: hold test mean error < 0.06 and worst < 0.15 at 12 and 24 joints, at ½×, 1×, 2×, 3× density; plus the board tests below.

**Predictions.** (1) the bend cord reaches the bar from 2-3 of 3 starts; (2) turn test: follow matches the hand rule (radius within 10%,
sideways and tail-off-path within 0.02 / 0.1 m), and beats tank and arc on a slalom (alternating steer), where arc swings the whole
body; (3) arena food: bending with straight legs eats at least as much as tank at 12-16 segments; at 4 segments little difference.
