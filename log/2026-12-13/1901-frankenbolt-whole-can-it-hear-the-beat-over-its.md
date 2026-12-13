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

## Results (written 19:18; `node sphero/whole_frankenbolt.cjs OUT.json`, 3 min 51 s; `node sphero/check_whole.cjs`)

Raw: [main run](../../sphero/results/whole_frankenbolt.json) (20 sensor worlds, seeds 31001-31020, per level; 10 arms; dose; exact-gap control; fresh beats) and [confirm run](../../sphero/results/whole_frankenbolt_confirm.json) (20 untouched worlds, seeds 33001-33020). One frozen ear checkpoint (hard, seed 11), one hand ring, simulated ball and sensor. Evidence type: live body in simulation. Toy: [Can it hear over itself?](../../docs/frankenbolt/whole.html).

Sanity first: the `ideal` arm in the new loop reproduces the 14:36 run on all 133 ticks (pushes equal, x and velocity to 1e-10; 12/15 hits, edits at 49 and 101).

"On time" = the ring made exactly two edits, to 12 within 13 ticks of 49 and to 8 within 13 ticks of 101. Hits = pushes on a knock's tick, of 15 (mean of 20 worlds). Self gain 2.

| Arm | Sharp sensor (d=0): hits, on time | Middling (d=.25) | Slow (d=1) |
|---|---|---|---|
| ideal flash | 12.0, 20/20 | 12.0, 20/20 | 12.0, 20/20 |
| deaf to itself (motion cannot reach the sensor) | 11.8, **19/20** | 10.8, **11/20** | 6.8, 0/20 |
| naive | 6.2, **0/20** | 6.0, 0/20 | 5.9, 0/20 |
| blank (shut the ear over the push) | 8.3, 0/20 | 6.3, 0/20 | 6.0, 0/20 |
| believe (a shut tick counts as heard) | 6.2, 0/20 | 6.0, 0/20 | 6.0, 0/20 |
| subtract (remembered push) | 7.0, 2/20 | 6.3, 0/20 | 6.2, 0/20 |
| soft push (post hoc) | 6.0, 0/20 | 6.0, 0/20 | 6.0, 0/20 |
| offbeat: listen, push one tick later, shut (post hoc) | 7.8, 1/20 | 6.7, 0/20 | 6.0, 0/20 |
| blank + subtract (post hoc) | 9.9, 0/20 | 8.4, 0/20 | 6.2, 0/20 |
| **offbeat + shut + subtract** (post hoc) | 10.1, **13/20** | 10.3, **9/20** | 6.8, 0/20 |

Confirm run on untouched worlds (the three-piece arm was designed after looking at worlds 31001-31004): deaf 16/20 and 14/20 on time at d=0 and .25; naive 0/20 and 0/20; three pieces **13/20 and 13/20**. Fresh beats (three stretches of five knocks, intervals drawn from 8, 12, 16; a stretch counts if the ring has the right length at its last knock), confirm run: ideal 60/60 and 60/60; deaf 60/60 and 53/60; naive 21/60 and 21/60; three pieces **57/60 and 52/60**.

The naive ear marked a knock on **214 of 215** of its own lone pushes at d=0 (220/220 at d=.25) and 19 of 20 naive rings never edited at all. Information the ear's report carries about "was there a knock" on ticks where the ball is pushing (plug-in mutual information over the 20 worlds, two-tick window): **0.84 bits** when motion cannot reach the sensor, **0.04 bits** when it can (d=0); 0.72 against 0.01 at d=.25.

What the trace showed (worlds 31001-31004, before the full run):
- At the sensor a push is about 150 of the ear's noise units, a knock about 22: its own act is about **7 times louder than the world**. Rolling rumble did not matter (same counts with rumble 0, .01, .03).
- A push has two edges (push start, brake start one tick later) and a tail of about three ticks. The remembered push cancels the tail to within the noise and leaves -41 and -21 units at the two edges, which the ear takes for knocks. More lessons (48 pushes) or reading between the two nearest lessons instead of a half-sample average did not help: to hide an edge of 150 units under a threshold near 5, the memory must be right in time and size to a few parts in a hundred, about 5 bits, on a sensor that samples every 20 to 100 ms with jitter.
- After a push the frozen ear is dull: a clean knock three ticks (0.6 s) later was missed (peak .1) in the offbeat arm, where the same knock is heard when the push cannot reach the sensor. Subtracting the tail removes this.
- So three pieces, none enough alone: the shutter covers the two edges; the memory covers the tail; and the motor contact one cell after the listening contact keeps the knock that says "you are right" outside the shutter.

### Against the predictions
1. Deaf-to-itself within one hit of ideal at d=0: **held** (11.8 against 12.0). Below 8/15 at d=1: **held** (6.8; the ear hears 7.5 of 15 knocks). Exact gap rule worse than the rounded one: **failed**, they are identical at d=0 and .25 (the ear does not slip a tick), and nearly so at d=1.
2. Naive hears its own pushes and never grows: **held**, more strongly than written (214/215; 0/20).
3. Blank grows late and mis-reads the return: **partly**. 0/20 on time, 17/20 made some edit at d=0. The cause I did not foresee is the dullness after a push.
4. Believe never grows: **held** (19/20 no edit).
5. Subtract within 2 hits of deaf-to-itself: **failed** (7.0 against 11.8). The stereotyped push is cancelled except at its edges, and the edges are enough.
6. Dose: **failed both ways**. Naive already hears 219/220 own pushes at self gain .25 (I expected it to break between .5 and 1); subtract is no better at low gain (4/20 at .25) and the three pieces barely change from gain .25 to 4 (13, 13, 12, 13, 12 of 20 at d=0), because the shutter, not the precision of the memory, deals with the edges.
What would have changed my mind did not happen: naive did not work, blank alone did not work.

### Reading
The ring's forecast is the animal's own plan, and the sense is shaken hardest by that plan. Left plain, the loop closes on itself: push, hear the push, take it for the knock, be confirmed. The animal can then never be surprised at the moments it acts, and those are the only moments the old beat and the new beat disagree about. What rescued it is an order of acts (listen, then move), plus two uses of the forecast (shut over what cannot be predicted finely, subtract what can). The three pieces still lose 3 to 6 worlds in 20 against the numb body; the remaining loss is knocks of the new beat that land in the two shut ticks.

Limits. One ear checkpoint; the self-motion gain and the rumble are guesses about a real BOLT (no floor trial); the shutter length (2 ticks), the one-tick delay and the memory are hand pieces chosen after four worlds; the gap rule is the hand rule of 14:36. At the slow sensor nothing works, numb or not: that loss is missed knocks, not self-motion.

### Effort and decision (manager)
About 20 minutes by the clock, one agent, no subagents; compute 4 min + 1 min confirm + seconds of probes. Treasurer view: the result changed the plan (the missing piece is an ear, not more ring), so stop adding hand arms. Sub-researches asked through the project coordinator at about 19:12 and started: (1) "School a tap ear that hears while rolling" (a field ear that also receives its own motor command; bar: the plain wiring reaches 16 of 20 on time), (2) "Tell a word from the beat in one knock stream" (the four-word ear in the same stream as the beat, no outside framing). Note left for the beat-vote line: its port is `HearingBrain.sense`; at the slow sensor missed knocks double a gap but keep its remainder on the ring.

Still open before Frankenbolt is whole: the schooled rolling ear in place of the three hand pieces; words in the same stream; the vote in place of the two-equal-gaps rule (slow sensor); the vibration and trust loops of 16:51 and 17:21 as the "remember the push" piece (they predict ringing after a knock; here the thing to predict is the own push); a real ball.

Lesson: L148 (L101, the fly's efference copy size, merged into it to stay under the cap of 80). Pool lead: debt/pool/2026-12-13-whole-frankenbolt-with-its-own-push-in-the.md.
