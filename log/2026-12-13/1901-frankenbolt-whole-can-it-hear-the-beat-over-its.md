## 2026-12-13 19:01 — Frankenbolt whole: can it hear the beat over its own pushes (prediction)

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L118 A whole creature resampled at any density (or jittered at 1x) starves, but lives again if every part settles its links toward its own 1x self after one remembered day: 76-97% of the exact bug's f
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 18:58: `RESEARCH: Finish Frankenbolt. Spawn sub researches when parts or methods are needed`. Signed claude:2ku3iz. Manager, coordinator and Treasurer judgments below come from the same agent (no subagents this round; sub-researches go out as separate threads through the project coordinator).

**What "finished" means here.** Frankenbolt is six studies today (log 14:36, 14:47, 15:52, 16:21, 16:51, 17:21), each with its own ideal input: the ring that refolds reads a perfect binary flash; the word ear reads knock times handed to it; the vibration and trust loops sit beside both. No run has the whole animal: knocks shake a sensor, the frozen ear turns the shaking into pulses, the pulses reshape the ring, the ring pushes the ball, **and the pushes shake the same sensor**. That last link is the uncertain one. Log 16:51 says so itself ("motor vibration would require a separate moving-body experiment"). Finished = one closed loop with no ideal input, and a named list of what each link loses.

**Lookup.** `frankenbolt`: only log 14:36. `efference reafference self motion ear`: nothing (the fly's efference copy in vision/efference.py is the nearest idea: subtract what your own turn predicts). `vote tap gap`: L141 (vote per ring on noisy taps; another thread is compiling that vote, so here the gap reader stays a named port). L70: test rival causes of surprise before acting. Reused unchanged: `Franken.Brain/Ring/World` (docs/frankenbolt/live.js, mode `position`), the frozen hard tap ear (docs/bolt/tapear.js, seed 11, 5000 steps), the BOLT planar twin.

**Principle.** The ring's forecast is the animal's own motor plan. A sense that is shaken by the act it forecasts gives evidence that is strongest exactly where the animal already agrees with itself. The question is whether Frankenbolt can still change its mind.

**Design** (`docs/frankenbolt/whole.js`, runner `sphero/whole_frankenbolt.cjs`). Beacon = a knock on the floor at each scheduled flash (8 through tick 24, 12 through 84, then 8; 15 knocks in 133 ticks, as log 14:36). Sensor = the tap twin's recipe run as one long stream (same ring, rock, low-pass, sample jitter, drops, drift, noise at level d = 0, .25, 1), one quiet second first for the ear's own-noise units. Self-motion = the ball's own acceleration from the planar twin, in g, along the cart's forward axis, times a gain `self` (1 = bare linear acceleration, 2 = plus an equal cart pitch; this is a twin assumption, no real ball), plus rolling rumble proportional to speed. Ear = frozen, streaming, threshold .5. A tick with an ear pulse is "heard". Gap reader = two matching gaps after a surprise, gap rounded to the nearest 4 ticks (the hand rule of 14:36 with one tick of slack; the exact rule is a control).

Arms, same knocks and sensor noise in each:
1. **ideal**: the binary flash (must reproduce 12/15 and the saved positions of 14:36 to 1e-10).
2. **deaf to itself**: sensor and ear in the loop, self gain 0 (what the ear alone costs).
3. **naive**: self-motion in the sensor, ear straight to the ring.
4. **blank**: the ring's own forecast shuts the ear for the push tick and the next (braking) tick; shut ticks count as "nothing heard".
5. **believe**: same shutter, but a shut push tick counts as "heard" (it hears what it expects).
6. **subtract**: a push template learned in 12 silent pushes before the run (mean sensor trace after own push command, per sample age) is subtracted from the sensor before the ear.

20 fresh sensor worlds per level (seeds 31001+), one ear checkpoint, self gain 2; then a dose sweep of self gain 0, .5, 1, 2, 4 on arm 3 and 6. Evidence type: live body in simulation (movement changes the next sensation), frozen ear, hand gap rule.

Scores: hits (push on the knock's tick; also within one tick), extra pushes, ticks of the two edits (ideal 49 and 101), false heard ticks, and **I(knock; heard)** in bits per tick, split into push ticks and coasting ticks (the knock train carries H(15/133) = 0.51 bits per tick).

**Predictions.**
1. Deaf-to-itself at d=0 matches the ideal within one hit; at d=1 the 100 ms sensor misses knocks and hits fall below 8/15. Exact-gap control is worse than the rounded reader at d ≥ .25.
2. Naive: the frozen ear takes its own push for a knock in most push ticks at self gain 2 (pushes are steps of about .25 g, knocks ring at .3 to 1.2 g; the ear was schooled to ignore slow tilt steps, so this could go the other way: under 20% would change my mind). If it does, heard = pushed, the ring hears its own period confirmed, and it **never grows at 49**: I(knock; heard) on push ticks near 0.
3. Blank: grows late (one beat later than ideal, the knock at 24 is shut) and then mis-reads the return to 8 because every third knock lands on a shut tick: a gap of 16 appears. Edits wrong or missing in most worlds.
4. Believe: does not grow at all at 8→12 (its own assumed knocks at 32, 40 keep the 8 gap alive between the real ones).
5. Subtract: within 2 hits of deaf-to-itself at d=0 and .25, because pushes from rest are stereotyped; rumble is not predicted, so some false pulses remain. Information on push ticks returns to at least half of the coasting-tick value.
6. Dose: naive breaks between self gain .5 and 1; subtract holds to 2 and breaks at 4 (the ear's asinh squashing makes subtraction before the ear exact but the sensor's dropped samples misalign the template at d=1).

What would change my mind about the principle: naive working as well as deaf-to-itself (the ear's step schooling already is the efference copy), or blank working (then mismatches alone carry the beat).
