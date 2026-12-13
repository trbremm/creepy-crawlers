## 2026-12-13 19:18 — One knock stream for the beat ring and the word ear (prediction)

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L70 Surprise beat movement as a cue to doubt the toddler's teacher. Repeated double taps fooled the change alarm 120/120. **Do:** test rival causes of surprise before acting. ([toddler], [ear])
  lesson L141 Rewire a live ring only while its spark sits at the moved contact (one interval taught every beat, 123/123). Noisy taps: a vote per ring (p+q counters) equals a p·q table on peaked noise (0.98-1.
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Sub-research of "Finish Frankenbolt" (owner 18:58, `RESEARCH: Finish Frankenbolt. Spawn sub researches when parts or methods are needed`). Signed claude:rqoi0l. One agent, no subagents.

**Question.** The four-word ear (docs/frankenbolt/listening.js: here, stop, again, me; five knocks, gaps .25/.6/1.2 s) reads a saying only when somebody cuts the saying out of the floor's knocks and hands it over. The beat is knocks on the same floor, 1.6 to 3.2 s apart. How can one pulse stream feed both the beat ring and the word ear with nobody cutting, and what does that cost in wrong commands?

**Lookup.** `tap word`, `beat`, `vernier`, `word ear`, `frankenbolt`. Reused unchanged: `Knocks.Listener` (the taught contacts of the four words; the supplied-framing arm is its `hear`), `Franken.Brain/World` in mode `position` (live.js), the BOLT planar twin. L141 (vote per ring on noisy taps) and L142 (a beat is ring sizes and a re-entry): they suggest that a beat should be read by where pulses fall round the ring, not by the last gap; I test the smallest version of that (three equally spaced pulses, whatever lies between). L70 (test rival causes of surprise): a knock off the beat has two causes here, a word or a new beat, so both readers get the rival's control. PR 350 (seams separate a product's remainder) rules itself out for now: it separates two numbers carried on one turn, and here the two sources are events in time with no shared carrier. Codex's rhythm reader is tempo-locked and two-gap (memory rhythm-reader), a mismatch for five-knock words.

**Principle (what I think framing is).** Supplied framing gives the ear one thing: *these knocks and nothing else*. An ear on a shared floor can get "these knocks" from coincidences on its delay line with no framing at all. What it cannot get alone is "nothing else", because the beat keeps knocking inside every word (the shortest word plus a 1.4 s silence either side is longer than the fastest beat). The ring already forecasts the beat. A forecast knock carries no news, so the ear may ignore knocks in the ring's forecast window and demand silence everywhere else. Prediction as the cut: each reader treats what the other predicts as not there.

In coding terms: the beat inserts knocks, a deaf sensor erases them. An ear lenient enough to survive an erasure (4 of 5) is the ear an insertion can fool. Knowing the other source should turn insertions back into silence.

**Port and evidence type.** Pulse times in ms, the port between the frozen tap ear and the brain. Live body in simulation (World of live.js: ring, planar twin, parked flag) but ideal pulses plus pulse-level damage; the sensor and the animal's own pushes are the parent thread's question (log 19:01) and are not in this run. Nothing is trained. Ear, mask and gap rules are handwritten and named as scaffolds.

**World.** 400 ticks of 200 ms (80 s). Beat 8 ticks to tick 100, 12 to tick 250, then 8 (the 8-12-8 of log 14:36, stretched so sayings fit). A beat knock falls mid-tick with 30 ms jitter. A saying starts every 7 to 11 s at a random moment: stop, here, again or me, each gap jittered 30 ms (people manage about ±50). Pulse damage: each knock dropped with probability .05, two pulses closer than 120 ms merge (the ear's refractory), a false pulse about every 30 s. 3 batches of 40 fresh worlds (seeds 41000+, 42000+, 43000+), about 9 sayings a world. Dose sweeps: drop 0/.05/.1/.2, mask width, saying rate.

**Word ears (same pulses in every arm).**
1. *Supplied*: the saying's own surviving pulses are cut out by the world and given to `Listener.hear` (4 or 5 of 5). The ceiling.
2. *Silence cut*: the ear cuts wherever 1.4 s pass with no pulse.
3. *Open strict*: delay-line coincidences on the live stream, all 5 contacts, extra knocks ignored.
4. *Open lenient*: the same, 4 of 5.
5. *Closed*: 4 of 5 and no other pulse inside the word's span.
6. *Closed, beat forecast away*: as 5, but pulses in the ring's forecast tick are not there for the ear (a contact that falls in that window counts as unknown).
7. *Closed, true beat away*: as 6 with the world's own beat knocks removed (what perfect knowledge of the other source buys).
8. *Closed, shifted mask* (control): as 6 with the window half a beat late. Same amount ignored, no knowledge.

**Beat readers.** (a) the hand gap rule of 14:36 (two equal consecutive gaps after a surprise, rounded to 4 ticks) on every pulse; (b) three pulses equally spaced by 8, 12 or 16 ticks (±1), whatever lies between; (c) the ideal flash, as reference.

**Scores.** Per saying: obeyed (the said word is the only command it causes), wrong command (any other word comes out), silent. Commands outside sayings per minute. I(said; heard) in bits per saying out of 2. The body: share of time its parked flag equals what the sayings ask (stop parks, here releases), pushes on the knock's tick while free, and the ticks at which the ring changes size.

**Predictions.**
1. Silence cut: under 5% of sayings obeyed at either beat. This is arithmetic, a control.
2. Open strict: no wrong commands (under 1%), but obeys only what loses no knock: about 75% at 5% drops ((.95)^5 = .77, less the merges).
3. Open lenient: obeys within 3 points of supplied framing, and pays 5 to 15% of sayings with a wrong command at the 8 beat (a beat knock lands on a contact of another word; here and stop share three knocks), about two thirds of that at the 12 beat.
4. Closed, no forecast: obeys under 25% (a beat knock is inside most words), wrong commands under 1%.
5. Closed with the ring's forecast: wrong commands back to supplied framing's level (within 1 point), obeyed within 10 points of supplied. The loss sits in the ticks after a beat change, while the ring still forecasts the old beat (those words go silent, not wrong), and in words whose knock falls in the 200 ms window together with a drop.
6. True beat away is within 3 points of the forecast arm outside the change windows. Shifted mask scores like arm 5 with no forecast (under 30% obeyed).
7. Cost law: the share of sayings that lose a knock to the mask is near 5 × window ÷ period (62% at 8 ticks for a 200 ms window), so a strict closed ear with the mask would obey under 40%. Leniency is what pays for the mask.
8. Beat ring: with reader (a) the size changes come a median of 10 ticks or more after the ideal flash's, because word knocks break the consecutive gaps; with (b) within 4 ticks. Neither makes a size change the beat did not ask for in more than 5% of worlds.
9. Whole animal, closed ear with forecast and reader (b): parked as asked at least 85% of the time (supplied framing 90% or more), and pushes on at least 80% of knocks while free.

**What would change my mind.** Open lenient with no wrong commands (then the words are already far enough apart and framing was never needed on this floor). The shifted mask doing as well as the forecast (then ignoring any fifth of the stream is enough and prediction is idle). Closed-with-forecast producing more wrong commands than open lenient (then the mask's unknown contacts cost more than the insertions they remove).

**Known prior art, as pointers.** Insertion and erasure channels in coding theory; auditory stream segregation (Bregman); efference copy. I expect rediscovery in small.
