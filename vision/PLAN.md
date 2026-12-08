# Vision schools for the eye ring (plan, 2026-12-08)

Owner's ask (12-08): "start with vision schools, following our approach of abstracting to very basic skills that can combine";
"write a plan for all of those". Status of each step is kept here and in `ROADMAP.md`. Numbers go in the log.

## The eye

An insect eye is a ring of identical units. Here:

- **Eye ring**: N ommatidia at bearings `phi_i = 2 pi i / N` in the body frame (`phi = 0` straight ahead, `+` to the left).
  Ommatidium i sees brightness `b_i` (0..1) through a Gaussian acceptance of width about one spacing (`360/N` degrees).
- **Volume**: one shared slice part (the bug's `leg.Part` volume: 16 points, positions and listener curves learned) repeated once per
  ommatidium and **closed into a ring** (`bug/vol.py` `Ribbon(loop=True)`). Slice i gets `b_i` as its input. Links come only from point
  positions (reach about 2 slices), so every ommatidium runs the same local rule on its neighbours. Nothing is per-location.
- **Output = an eye-sized field ring.** Each slice has one read-out `o_i`. The eye's output is the same geometric arrow the field port uses,
  taken over the eye: `m = (2/N) sum_i o_i (cos phi_i, sin phi_i)`. When the read-outs form the port's own pattern,
  `o_i = m_x cos phi_i + m_y sin phi_i`, this read gives `m` back exactly at **any N** (any N >= 3). So the eye writes the port's language
  directly and a 16-point field slice (`ribbon/fieldport.py`) can carry it on with no translation.
- **Scalar outputs** (motion, looming) use the `dip` code of the field port: one number, read as the mean of the read-outs.

Because the rule is shared and local, every school is tested on eyes with **more and fewer units than trained** (trained N = 12; tested
N = 6, 8, 16, 24, 32), with the time to settle allowed to grow with N.

## The four schools (basic skills)

All schools: 3 seeds, 2,000-3,000 steps, inputs that change during a sequence (steps, ramps, objects appearing and leaving), so the part
must follow its current input (decision of 12-07/12-08). Scored after a settling window.

### 1. Bearing: "where is the bright thing?" (first)
- **Input**: 0-3 blobs (angular radius 10-45 degrees, brightness 0.1-1) on a dim, noisy background; blobs appear, vanish and drift.
- **Teacher**: the port's cosine pattern pointing at the brightest blob, `o_i* = s cos(phi_i - theta*)`, with strength
  `s = min(1, a_max / 0.3)` (0 in the dark). With two blobs the brighter one wins (training scenes keep the runner-up at most 0.7 of it).
- **Why it is not trivial**: the raw brightness dipole already points at a single blob, but it averages two blobs, scales with brightness
  and size, and is noisy. The school must turn a local bump into a clean global pattern (information has to travel round the ring through
  local links) and must choose one blob (winner-take-all from local rules).
- **Scores**: angular error of the arrow against the brightest blob (median and share within 15 degrees), arrow length, both for one blob
  and for two blobs; the dark output; baseline = the raw brightness dipole (no school).

### 2. Motion: "which way does the world slide?" (first)
- **Input**: a textured surround (random blobs and gratings, features at least 1.5 spacings wide) turning round the eye at
  `v(t)` ommatidia per tick, `|v| <= 0.5`, `v(t)` a random line of steps and ramps (`bug/cord.line`). This is what a turning body sees.
- **Teacher**: every slice outputs `v / 0.5` (dip code, read as the mean). Sign = direction of slide.
- **Why it fits**: the classic insect motion detector (Hassenstein-Reichardt) is a delay plus a neighbour comparison. The volume has
  both: leaky points (delay) and the axis term `G dz/d` that tells "neighbour ahead" from "neighbour behind".
- **Scores**: sign agreement and RMSE of the mean read-out against `v / 0.5`; tests on texture kinds not trained (pure gratings, single
  bars) and on other N. Speeds are in ommatidia per tick, so the same local rule should hold at any N.

### 3. Edges: "where does brightness change?"
- **Input**: a surround made of a few flat patches (walls, logs, gaps) with soft or hard borders.
- **Teacher**: per slice the local contrast `|b_(i+1) - b_(i-1)|` (normalised), and a second read-out: the port arrow toward the
  nearest strong edge on each side.
- **Use**: wall-following (below). Also the first step of shape vision.

### 4. Looming: "is something growing fast?"
- **Input**: a dark disc whose angular size grows (approach) or shrinks (retreat) or slides at constant size; speeds varied.
- **Teacher**: a scalar alarm `tanh(k * (d theta / dt) / theta)` for growth only (0 for shrinking or sliding), plus an arrow toward the loom.
- **Why it is hard for a ring**: expansion means both edges of the disc move apart. A loom detector is two motion detectors of opposite
  sign side by side, so this school should start from the motion part (transfer), not from scratch.

## How they combine through ports

Each part speaks the field port (an arrow, or one number in the `dip` code). Combinations are boards, not new schools:

| Behaviour | Board | New small part needed |
|---|---|---|
| **Seeking** (food, light) | bearing arrow -> **steer part** -> cord -> legs | steer part: arrow -> turn line (turn toward the arrow; full turn when it is behind; slow search turn when it is empty) |
| **Fleeing** | loom alarm gates (bearing of the loom -> **invert** -> steer); motion tells which way the threat moves | an invert (a NOT on the arrow: a twisted port or the `invert` part) and a gate |
| **Wall-following** (the bug stuck on logs) | edge arrow on one side -> steer that holds the edge at ±90 degrees | a "hold at angle" steer: the same steer part fed an arrow turned by 90 degrees (a turned port) |
| **Steadying the course** (optomotor reflex) | motion -> steer with the opposite sign | none: motion's scalar goes straight into the steer line |

The interesting test of the method is that **seeking, fleeing and wall-following share the steer part** and differ only in which eye part
feeds it and how the port is turned.

## First steps (this thread)

1. Bearing school, 3 seeds, N = 12; tests at N = 6-32 (`vision/bearing.py`).
2. Motion school, 3 seeds, N = 12; tests at N = 6-32 and on unseen textures (`vision/motion.py`).
3. Steer part on the bearing arrow, 3 seeds (`vision/steer.py`).
4. **Seeing bug**: the trained bug (`bug/bug.py`), with its two hand-computed food eyes and seek part replaced by
   food eye ring (N = 12) -> bearing -> steer (`vision/seebug.py`). Arena as `bug.py arena` (same 30 worlds, 4 and 8 segments). Compare
   with the old seek bugs and the teacher. The ring sees behind the bug; the old two eyes see only in front.
5. Parts go to the part library (thread "Build a part library on the standard port") as they land.

## Relation to other work

- **Ring attractor port** ("Compose volumes seamlessly by geometry"): a Mexican-hat ring that holds a bump is close to what the bearing
  school must learn (a winner-take-all bump on a ring). If that port lands, compare it with the trained bearing ring, and try it as the
  bearing ring's read-out stage.
- The field port's `dip` code beat `rot` (LOG 2026-12-08 10:19). The eye arrow needs both components, so the bearing part writes `rot`;
  if `rot` carries badly along a cord, the steer part can sit right after the eye (short path).

---

# Revision 2 (2026-12-08 14:30): the eye as a column stack

Owner (14:28): "How do real eyes relay signals?", then "Yes" to rewriting the plan around the answer. Status of revision 1 above:
bearing (mirror-paired), motion (high-pass or delayed stratum), steer and the seeing bug are done (PR 36); edges and looming not started;
the moire eyes failed (space 0/3, time 1/6); lens and cone are shape components (screens only).

## What real eyes do that we don't yet

1. **They keep the map.** Every layer is a sheet of columns, one per ommatidium (insects) or tiling the retina (vertebrates), and
   neighbours stay neighbours from the eye to the brain. Our eye collapses the ring to one arrow at once.
2. **They stack simple layers.** Insect optic lobe: **lamina** (reports change: high-pass), **medulla** (compares a column with its
   neighbour after a delay: the motion detector), **lobula / lobula plate** (big cells that sum over the eye: wide-field motion, looming).
   Each layer does one simple job with the same circuit in every column.
3. **They run parallel maps.** About 20 ganglion-cell types each tile the vertebrate retina: edges, ON, OFF, each motion direction.
4. **The map crosses over between layers** (the insect chiasm): it arrives mirrored.
5. **Graded signals for short hops, spikes for long lines.** (Not modelled here.)

## The new architecture

- **Column stack.** The eye is a ring of N columns. Each column is a stack of strata at the **same angular spacing** (the spatial moire
  lesson: unequal spacing breaks the shared rule). Layer k is a ring of N slices at radius r_k, within reach of layers k-1 and k+1; links
  come from positions only, as now. Each layer has its own part, shared by all N columns. (`vision/strat.py` with `MOIRE=0` is already a
  two-layer stack; it generalises to L layers.)
- **Relay ribbon (the new port).** A ring of N slices that hands a layer's whole map to the next part one tick later, column by column,
  instead of the field port's single arrow. Map-preserving, like the cord relay but round the ring. The field port's arrow is kept as the
  *last* step, where a summary is wanted (steering).
- **Chiasm as an operation.** A crossing between two layers mirrors the map (column i -> column -i). Hypothesis: a stack with one crossing
  has no net handedness (as the mirror-paired eye) without running the eye twice.

## Steps, in order (3 seeds each, predictions logged before each)

1. **Lamina school.** One layer over the receptor stratum; target per column: its change since the last tick (4 db). Tested on N = 6-32.
   Goal: replace the hand-made high-pass input of motion v2 with a trained layer.
2. **Medulla school on the frozen lamina.** Target per column: the local slide of the scene at that column (signed speed where there is
   contrast; 0 elsewhere). Compared with motion v2 (hand high-pass) and with the delayed-stratum eye. The wide-field number is then the mean.
3. **Chiasm test.** Bearing as a two-layer stack, with and without a crossing between the layers, against the mirror-paired eye: does
   one crossing remove the handedness that broke the one-ring bearing on other eye sizes?
4. **Relay ribbon.** Carry a map through D relays with no loss; join lamina and medulla parts trained apart (different seeds) through it,
   as the field port was tested (every ordered pair of seeds).
5. **Parallel maps.** Bearing (a bump layer with lateral inhibition, the vertebrate horizontal-cell job), motion and edges as sibling
   layers over one shared lamina.
6. **Lobula summaries.** Wide-field motion (mean), loom (two opposite motion halves growing apart), bearing arrow -> field port -> steer.
   Seeing bug v2 built from the stack.

Looming and edges from revision 1 become layers of this stack (steps 5-6) instead of separate eyes.
