## 2026-12-13 19:20 — Rolling tap ear with an efference copy: design and predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L11 Hardest-first carries when the hard case scales the same dynamics (body), not across a sampling threshold (tap ear). **Do:** school the hardest of each kind of difficulty. ([toddler], [ear], [roll
  reflex L20 (you changed sphero/rollear_world.cjs) Check the information limit before tuning: the first hard end of the tap ladder was past it, and velocity noise above ~0.02 m/s blocks the settle rule. **Do:** show an oracle can d
  reflex L31 (you changed sphero/rollear_world.cjs) Direction can live in movement, not in the sensor: BOLT's "listen twice" side came from listening after moving, not from prealignment. **Do:** run the ablation that removes the cla
  reflex L70 (you changed docs/frankenbolt/whole.js) Surprise beat movement as a cue to doubt the toddler's teacher. Repeated double taps fooled the change alarm 120/120. **Do:** test rival causes of surprise before acting. ([toddler
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Sub-research of "Finish Frankenbolt" (log 2026-12-13 19:01, owner 18:58 `RESEARCH: Finish Frankenbolt. Spawn sub researches when parts or methods are needed`). Signed claude:sm4d58. Role: school worker (the Frankenbolt thread is the builder and set the bar). No subagents.

**The gap, named at its port.** In the whole animal (`docs/frankenbolt/whole.js`) the ear's port is `(v, dt) -> p(a knock just arrived)`: v = accelerometer minus rest, in the ball's own quiet-noise units. The frozen ear (`sphero/tapear.py`, arm hard, seed 11) was schooled on a ball that never moves. With the loop closed it calls 214 of 215 own pushes a knock; the ring hears its own period confirmed and never changes beat (0 of 20 worlds at level 0 and .25). Three hand fixes together (shutter, remembered push subtracted, motor one cell late) reach 13 and 9 of 20; with motion kept out of the sensor ("deaf to itself") 19 and 11.

**The question (cognition, not tuning).** What must a sense know to tell "the world did that" from "I did that"? Two candidate sources of the distinction, and they are different channels:
1. **The command** (efference copy): the ear is told what the body just ordered and learns what that order feels like.
2. **The geometry**: in the Skin twin a push shakes the nose axis (sensor x) and a knock rings mostly along up (z). A field over directions could simply listen across the nose and need no copy. That twin geometry is an assumption (a real ball pitches when it pushes, which puts own motion on z as well).
So the school varies the assumption (`lift` = share of own acceleration that also shows on z, new Skin option, 0 in the animal) and runs a control ear with the copy input cut. The copy has a job only where geometry leaves the two causes mixed.

**Lookup.** `tap ear efference roll`: L11 (hardest of each kind, or the range: so the school covers levels 0 to 1 and stationary lessons stay in), L20 (information limit first, below), L101 (a copy must err small: here the ear learns the size of its own push itself, and the school hides the gain from it by drawing it per life from .25 to 4), L06 (sign by geometry: the copy enters as an arrow along the nose, projected on each point's direction like the accelerometer, so its sign per point comes from where the point sits). L70: rival causes of surprise (here the rival cause of a jolt is the animal itself). Shelf reuse: the field ear's form (one shared GRU rule per direction, neighbour mean, mean readout) and its stationary twin, unchanged. Vision's forward cell F (`vision/efference.py`) is the same idea for an eye; not reusable here (ring of eye columns, turn command).

**Information limit (L20), before schooling.** A knock is about 22 own-noise units at level 0, a push about 150 along the nose at gain 2. Rumble after the sensor's low-pass is about 2 to 3 units. With lift 0 the up axis during a push holds only rumble, so a knock on the push's own tick is 8 or more times the noise there: possible. With lift .3 and gain 4 the push puts about 90 units on up, so the ear must predict its own push to within about a tenth to see a coincident knock. Pushes from rest are stereotyped, pushes while still coasting are not; I expect a real loss there and report recall by push age rather than tune it away. Level 1 (100 ms rows) is past the limit for the animal already without motion (deaf: 0 of 20), so the bar sits at levels 0 and .25.

**Design.**
- World: `sphero/rollear_world.cjs` cuts short lives from Skin and the planar twin: a quiet second, then 16 ticks; pushes at random (gap of 2 ticks or more), knocks at random, and on 45% of pushes a knock on the same tick (the locked animal's case). Per life: level d from 0 to 1, self gain 0 (1 in 8) or log-uniform .25 to 4, rumble 0 to .09 g per m/s, lift -.3 to .3. Each row carries the command (1 during a push tick).
- Ear: `sphero/rollear.py`, the field ear of tapear.py with two more inputs per point, cmd times the point's nose component and cmd. Density-averaged neighbour links as before; 16 points for the first quarter, then 8, 16, 32 or 48 jittered points per batch. Each batch: 16 rolling lives and 8 stationary recordings of tapear.py (all six classes) at one level.
- Arms: **copy** (command given) and **nocopy** (same school, command input held at 0). 3 seeds each (11, 29, 47), 3000 steps. Test-time controls on copy ears: command cut, command one tick late.
- Same port: `Whole` gets an `ear` option `(v, dt, cmd) -> p`; `TapEar.stream` reads the two extra inputs when the weights have them. Arm `naive` otherwise untouched.

**Tests.** (a) At rest: tapear.py exam (seed 9000, 5 levels, 8 to 48 points), pairs right and false commands against the frozen hard and mix ears. (b) Deafness: one push, one knock at ages -0.2 to 1.4 s, fresh lives, recall by age, frozen and new ears, lift 0 and .3. (c) Whole animal, arm naive: on time out of 20 at levels 0 and .25 on the reference seeds 31001+ and on fresh seeds 41001+, fresh beats, 8 to 48 points, then self gain .25 to 4, rumble 0 to .09, lift 0 and .3. (d) I(knock; heard) on push ticks and coasting ticks.

**Predictions.**
1. Copy ears hear own pushes as knocks in under 5% of lone pushes (frozen: 99%) and the animal lands both edits on time in 16 or more of 20 at level 0. At level .25 I expect 12 to 16: the frozen hard ear is weak there even at rest (58% of pairs), a range-schooled ear was 86%, so most of the gain at .25 comes from the range and not from the copy.
2. Nocopy ears do nearly as well as copy ears at lift 0 (geometry is enough) and clearly worse at lift .3. If nocopy matches copy at lift .3 too, the copy is not what separates self from world here and I will say so; the shape of a push in time would then be the cue.
3. Cutting the command on a copy ear at test brings the false knocks back (above 50% of lone pushes) if the ear leans on it. Under 10% would mean it learned the geometry and ignores the copy.
4. Deafness after a push: frozen about 0.6 s; copy ear under 0.2 s at lift 0, and a real dip (recall below 70%) on the push tick at lift .3 and gain 2 or more.
5. At rest the new ears are within 5 points of the mix ear on pairs at every level (stationary lessons are a third of each batch), and above the frozen hard ear at levels 0 and .25.
6. Bits on push ticks return to at least half of the deaf arm's (0.84 at level 0).

What would change my mind about the principle: the copy ear failing where the gain is far from the school's middle (then the copy only works as a tuned template, the L101 trap), or nocopy winning everywhere.
