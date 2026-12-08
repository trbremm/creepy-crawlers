## 2026-12-08 10:34 — Part library on the field port: design and predictions (before running)


**Owner (project chat):** picked "a small part library": train each part once, only against the standard port, then compose creatures from a
menu, shown on the bestiary page. Follow-up: "Assemble the bugs with them as they come out", so every part that lands is tried in a bug at once.
The standard port is the field port of LOG 10:05 / 10:19 (PR 28). Running on Roland, CPU, one thread per process.

**The standard (one hand-written thing, `library/port.py`).**
- A **field slice** is a ring of 16 points at even angles (r 0.6, z 0.5). Its state is set each tick: h_k = m_x cos θ_k + m_y sin θ_k.
  It carries one **arrow** m = (m_x, m_y): two numbers in about [−1, 1].
- Any slice's **arrow** is read the same way, from the places of its points: m = (2/16) Σ_k h_k (cos θ_k, sin θ_k). No trained read-out.
- A **join** copies the arrow a source slice had one tick earlier into a field slice. A sensor writes its value into a field slice.
- Two operations on a join, both geometry: **half turn** (m → −m, the field slice turned 180° about the axis) and **mirror** (m_x → −m_x).
  The right legs are the left leg part with its (wave, steer) input joined through a half turn. Nothing else is mirrored by hand.

**Part kinds.**
- **Chain** (one slice repeated, one slice per body segment): reads the field slice before it, writes its own arrow (x only, the `dip` code).
  Pieces of chains from different seeds are joined through a field slice. Jobs:
  - `body`, `invert` (the wave): the parts of LOG 10:19 (`ribbon/runs/field_dip_*`), copied into the library, not retrained. Invert seed 1 failed then and is listed as failed.
  - `relay` (the steer cord): new, same school as fieldport.py but the signal is the slow steps-and-ramps line of `bug/cord.py`.
- **Ring**: a chain part closed on itself with one field slice in the ring; kicked once through that slice, then the slice copies the slice before it. An `invert` ring of n slices plus the field slice keeps a sine of period 2(n + 1) when n is odd. That is the clock.
- **Cell** (a few part slices between input field slices, outputs read as arrows of part slices). Trained in the loop against the port:
  - `leg`: slices [F(wave y, steer s), P, P, F(swing angle/AMAX, lift 2h−1)]; out: swing speed = x of slice 1, lift speed = x of slice 2. Taught by the reflex teacher of `bug/handcheck.py`, DAgger on the 4-segment millipede, as `bug/leg.py`.
  - `seek`: [F(left eye, right eye), P]; out: steer = x of P. Teacher as `bug/seek.py` v2 (with dark stretches).
  - `antenna` (new; the bug gets stuck on logs): [F(steer from seek, 0), P, F(left feeler, right feeler)]; out: steer = x of P. Teacher: turn away from the touching feeler, harder when both touch, otherwise pass seek's steer. Feelers are `walk/world.py`'s sense (hand geometry, a sensor like the eyes).

**Library format (`library/parts/`).** One `<name>.pt` (the part's places, curves, self term and bias; nothing else) and one `<name>.json`:
kind, job, seed, port layout (which slices are field slices, what each carries, which arrows are outputs), the school and its settings,
scores, and `ready` (the part meets its bar) or not. `python library/lib.py` lists the shelf.

**Composer (`library/compose.py`).** A creature is a JSON spec: for each module, which library parts (by name, any seeds), how many slices,
and what feeds it. The bug spec: clock ring → wave chain (pieces) → each segment's legs; eyes → seek → [antenna] → cord chain (pieces) → each
segment's legs; each leg its own library part (left as is, right through a half turn). Nothing is trained in the composer.

**Order (bugs assembled as parts land).**
1. Clock rings and wave chains from the field parts that exist now. Bug A: library clock + wave with the old cord, legs and seek (they take plain numbers; the wave's arrow x is that number).
2. Cord relay school (3 seeds). Bug B: + library cord.
3. Seek school (3 seeds). Bug C: + library seek.
4. Leg school (3 seeds). Bug D: every part from the library.
5. Antenna school (3 seeds) and an arena with logs. Bug E: + antenna.
Each bug: 4, 8, 12 and 16 segments; many random seed mixes (every module's seed drawn at random, legs each their own draw), 30 food worlds
as `bug/bug.py arena` (60 s); compared with the hand-rule bug and the old bug (12.9–15.0 food per minute at 4 segments, 8.2–9.5 at 8).

**Tentacle.** Another thread is moving the tentacle onto the field port. I will reuse its parts as library entries when they land rather
than train my own.

**Predictions.**
- L1. Clock: rings of the field `invert` part (seeds 2, 3) with one field slice keep period 2(n + 1) within 0.5 ticks and amplitude within
  20% of the first pass for 3,000 ticks at n = 9, 11, 13 (6 of 6). Seed 1 (failed part) makes no clock.
- L2. Bug A eats within 15% of the old bug at 4 and 8 segments (same seeds for cord, legs and seek).
- L3. Cord relay: at least 2 of 3 seeds learn (12 slices); mixed-seed cords with field slices every 4 segments follow a steady and a
  changing line at 16 segments in 20 of 20 random mixes.
- L4. Seek: RMSE to the teacher ≤ 0.10 in 3 of 3 seeds.
- L5. Leg: at least 2 of 3 seeds walk ≥ 80% of the teacher's distance on 4 segments, and every learned seed walks on 3–16 segments.
  This is the risky one: a cell hears its inputs one slice away instead of through trained input gains, and has no trained read-out.
- L6. Bug D (all library, random seed mixes over learned parts only): at 4 segments, median food within 25% of the old bug; at 16
  segments, more food than the straight-walking hand bug in at least 80% of mixes.
- L7. Antenna: in an arena with logs, bugs with the antenna spend less time stuck (head moved < 0.3 m in 5 s) than bugs without it, in
  at least 2 of 3 antenna seeds.
