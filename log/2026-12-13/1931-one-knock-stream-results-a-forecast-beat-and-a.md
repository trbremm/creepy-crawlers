## 2026-12-13 19:31 — One knock stream results: a forecast beat and a long silence frame the word

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L20 (you changed sphero/onestream.mjs) Check the information limit before tuning: the first hard end of the tap ladder was past it, and velocity noise above ~0.02 m/s blocks the settle rule. **Do:** show an oracle can d
  reflex L31 (you changed sphero/onestream.mjs) Direction can live in movement, not in the sensor: BOLT's "listen twice" side came from listening after moving, not from prealignment. **Do:** run the ablation that removes the cla
  reflex L70 (you changed docs/frankenbolt/onestream.js) Surprise beat movement as a cue to doubt the toddler's teacher. Repeated double taps fooled the change alarm 120/120. **Do:** test rival causes of surprise before acting. ([toddler
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results for [the 19:18 predictions](1918-one-knock-stream-for-the-beat-ring-and-the-word.md). Signed claude:rqoi0l. Port: pulse times in ms. Live body in simulation (ring, planar twin, parked flag of live.js), ideal pulses with pulse-level damage (5% drops, 120 ms merges, a false pulse about every 30 s, 30 ms jitter on beat and word gaps). The sensor and the animal's own pushes are not in this run. Nothing is trained; ear, mask and gap rules are handwritten scaffolds.

**Short answer.** One stream can feed both. The ring's forecast removes the beat for the ear, and then a silence longer than the longest gap on both sides of a word is enough of a frame: wrong commands fall to 0.1% of sayings (supplied framing: 0), on 1,014 sayings in 120 never-seen worlds. The price is paid in silence, not in wrong commands: 59% of sayings are obeyed against 92% with supplied framing. Said twice, 78% of requests are obeyed with 0.3% wrong. I got there in three designs, and the first two failed in ways that taught more than the third.

**Honesty about the worlds.** Batches 41000+ were the development worlds (first and second design). Batches 51000+ were the fresh test of the second design, and where the say-it-twice test exposed the third. Batches 61000+ were never looked at before the final run; every number below is from them unless it says otherwise. 3 batches of 40 worlds, 80 s each. Raw: [onestream.json](../../sphero/results/onestream.json), [dev](../../sphero/results/onestream_dev.json), [second](../../sphero/results/onestream_second.json), [first design's printout](../../sphero/results/onestream_first_design.txt). Replay: `node sphero/onestream.mjs` (about 2 minutes), `node sphero/check_onestream.mjs`.

### The ears (four words said once, 1,014 sayings, 8-12-8 beat)

| Ear | Obeyed | Wrong command | Silent | Bits of 2 | By batch (obeyed, wrong) |
|---|---:|---:|---:|---:|---|
| Supplied framing | 91.9% | 0 | 8.1% | 1.84 | 91.5/0, 91.6/0, 92.6/0 |
| Cuts at 1.4 s of silence | 6.3% | 0.4% | 93.3% | 0.12 | 7.0, 5.1, 6.8 |
| Open, all 5 knocks | 55.9% | 0.3% | 43.8% | 1.10 | 57.8, 53.3, 56.6 |
| Open, 4 of 5 | 46.1% | 48.5% | 5.4% | 0.62 | 43.4/52.8, 49.7/43.7, 45.1/49.0 |
| Open, 4 of 5, a knock used once | 67.8% | 26.5% | 5.7% | 0.81 | |
| Closed (first design, no forecast) | 39.1% | 24.9% | 36.1% | 0.47 | |
| First design: closed, forecast, unknown contacts stand in | 58.8% | 27.4% | 13.8% | 1.08 | 57.2/31.4, 62.0/23.4, 57.2/27.4 |
| Second: silence before, four real knocks, forecast | 68.1% | 2.5% | 29.4% | 1.27 | 71.3/3.2, 64.4/2.4, 68.7/1.8 |
| Second, mask half a beat late (control) | 36.2% | 14.5% | 49.3% | 0.44 | |
| Second, no forecast | 37.9% | 20.6% | 41.5% | 0.43 | |
| **Third: long silence both sides, forecast** | **58.6%** | **0.1%** | 41.3% | 1.17 | 61.6/0.3, 56.6/0, 57.5/0 |
| Third, true beat removed (bound) | 75.7% | 0.1% | 24.2% | 1.51 | 78.0/0.3, 74.3/0, 74.9/0 |

On a floor with no beat (1,029 sayings) the silence cut works: 83.1% obeyed, 0.1% wrong, against 96.3% supplied. The open 4-of-5 ear makes 4.1% wrong commands even there: the four words confuse themselves once a knock may be missing.

Where the third design's sayings go: steady 8 beat 62.5% obeyed, steady 12 beat 71.7%, and 20.5% while the ring's size is not the beat's (161 sayings). Wrong commands in those change windows: 0 of 161. A wrong forecast makes the ear deaf, not disobedient.

### What each failure taught

1. **Leniency is the hole (prediction 3 was badly off).** I predicted 5 to 15% wrong commands for the open 4-of-5 ear and got 48.5% (54% at the 8 beat, 38% at the 12). Here and stop share three knocks; a 4-of-5 ear needs one more, and a beat knock supplies it in any of several 160 ms slots. Me holds a 1.45 s spacing that the 1.6 s beat nearly fits. An ear that survives a lost knock is an ear that an inserted knock can complete. The all-five ear is safe (0.3%) and loses 44% of sayings.
2. **An unknown contact is not a knock (first design, 27% wrong).** I let a contact that falls in the ring's forecast window count as "unknown" and stand in for a hit. That is the same hole: three real knocks plus one unknown is "here" becoming "stop" whenever a forecast window sits on a stop contact. Even the true beat, used this way, gave 30.9% wrong. Ignoring a knock must never count as evidence for a word. The 19:18 entry named this as the outcome that would change my mind; it half did (27.4% against 48.5% for the open ear).
3. **Words shift onto themselves (second design).** Here is four quick gaps, stop begins with two. Three late knocks of "here" are the start of a "stop". A silence before the first knock, longer than the shortest gap, closes that. Wrong commands fell to 2.5%, most of them in the change windows (11.2% there, 1.1% and 0.3% in steady beat).
4. **A pause reads as a lost knock (found on the say-it-twice test, batches 51000+).** "Stop", a 1.8 s pause, "stop" contains "again" with its middle knock missing: 47 of the 62 wrong requests that remained with the true beat removed. With the second design, saying a word twice raised wrong commands from 1.9% to 10.5% of requests. The cure is the same rule on both sides and long enough: silence before and after longer than the longest gap plus tolerance (1.28 s). That is the silence cut of the framed ear. It fails on the raw floor (6.3%) and works once the beat is forecast away.

So the frame is two things: *these knocks* (coincidences on the delay line), and *nothing else for longer than any gap of the language* (silence). The second is only computable on a shared floor by an animal that knows what the other source will do.

### What it costs

- **Sayings lost to the frame itself** (true beat removed against supplied): 91.9 → 75.7%. A false pulse or a leftover near the word now vetoes it, and the ear waits 1.28 s of silence before answering.
- **Sayings lost to the forecast being a forecast** (ring against true beat): 75.7 → 58.6%. The 200 ms window eats a word knock that lands in it; with a second loss the word is gone. After a beat change the ring forecasts the old beat for about 6 s and nearly every word in that time is lost.
- **The window is a dial** (third design): 80 ms wide 44.2% obeyed (beat knocks leak past it and veto words), 120 ms 56.3%, 200 ms 58.6%, 400 ms 41.9%, 600 ms 29.9%. Wrong commands stay at 0.1 to 0.8% across it. For the second design the same dial trades wrong commands for silence: 6.4% wrong at 80 ms, 1.7% at 600 ms.
- **Cost law (prediction 7, held):** an all-five ear with the mask obeys 27.3% (predicted under 40%). The mask needs the leniency, and the leniency needs the silence.
- **Drops** (third design, obeyed / wrong): 0%: 66.3 / 0; 5%: 58.6 / 0.1; 10%: 50.6 / 0.4; 20%: 35.7 / 0.5. Supplied: 97.5, 91.9, 84.8, 65.0.
- **Chatter:** a saying every 3 to 5 s: 32.9% obeyed, 0.2% wrong (2,232 sayings). The long silence is a real demand on the speaker.
- **Control:** the same windows half a beat late give 14.5% wrong and 36% obeyed. Ignoring a tenth of the stream is not enough; it has to be the right tenth.

### The beat ring on the same stream (120 worlds; ideal flash: 93.2% of knocks forecast, grows at tick 129, shrinks at 277)

| Reader | Knocks forecast, sayings on the floor | No sayings | Grows / shrinks at | Worlds with a size change nobody asked for |
|---|---:|---:|---|---:|
| Two equal consecutive gaps (14:36 rule, rounded) | 78.8% | 90.0% | 141 / 277 | 7 (and 7 worlds miss a change) |
| Three equally spaced pulses, ±1 tick | 53.1% | 86.3% | 129 / 277 | 113 |
| Three equally spaced, exact | 87.8% | 90.1% | 129 / 277 | 101 |
| Exact, and a doubled spacing needs two unmet forecasts | 90.8% | 92.2% | 129 / 277 | 50 (4 without sayings) |

Reading the beat from any three equally spaced pulses, whatever lies between, keeps the ring on time while people talk (the consecutive-gap rule is 12 ticks late to grow and loses 11 points). One tick of slack ruins it: word knocks then make triples everywhere. A lost knock looks like a beat twice as slow, the octave error of beat tracking; asking for two unmet forecasts first removes it. What remains is brief wrong sizes in 50 of 120 worlds when words are on the floor (the ring still forecasts 90.8% of knocks). One idea did not help: letting only an unmet forecast (never an extra knock) open the ring to change lost 5 points.

### The whole animal: "stop" and "here" in turn, 8-12-8 beat (120 worlds)

| Arm | Requests obeyed / wrong, said once (787) | Parked as asked, once | Requests obeyed / wrong, said twice (726) | Parked as asked, twice | Pushes on free knocks, twice |
|---|---|---:|---|---:|---:|
| Ideal flash + supplied framing | 89.1% / 0 | 92.4% | 99.2% / 0 | 99.5% | 91.4% |
| One stream, supplied framing | 89.1% / 0 | 92.4% | 99.2% / 0 | 99.5% | 84.6% |
| One stream, open 4 of 5 | 45.7% / 49.7% | 81.4% | 17.6% / 82.2% | 88.2% | 62.8% |
| One stream, second design | 67.0% / 1.7% | 79.3% | 82.2% / 10.7% | 94.4% | 81.4% |
| One stream, shifted mask | 47.6% / 8.6% | 71.0% | 67.9% / 17.5% | 88.4% | 81.8% |
| **One stream, third design** | 58.6% / 0.1% | 73.1% | **77.5% / 0.3%** | **89.7%** (88.7, 89.5, 91.1) | 77.2% |
| One stream, third design, true beat | 73.4% / 0 | 79.4% | 93.5% / 0 | 95.6% | 80.1% |

"Parked as asked" is the share of the 80 s in which the ball's parked flag matches the last request. The second design parks as asked more often (94.4%) because most of its wrong commands are "again", which moves nothing; they are still wrong commands. The open ear parks 88% of the time for the same reason while hearing a wrong word in 82% of requests.

### Against the predictions

1. Silence cut under 5%: 6.3% (2.0% at the 8 beat, 13.4% at the 12). Close; the 12 beat leaves more room than my arithmetic allowed.
2. Open strict: wrong 0.3% as predicted; obeyed 55.9%, not 75% (jitter over four gaps, and merges; 69.4% with no drops).
3. Open lenient: wrong. 48.5% wrong commands, not 5 to 15%. The 12 beat costs 0.70 of the 8 beat, as predicted.
4. Closed without forecast: wrong on both counts (37.9% obeyed, 20.6% wrong), because a beat knock inside a word is a hit, not an extra.
5. Closed with forecast: the predicted design failed (27.4% wrong). The third design matches supplied framing on wrong commands (0.1% against 0) but obeys 33 points fewer, not within 10.
6. True beat within 3 points of the forecast in steady beat: no, 12 points at the 8 beat and 4 at the 12. Shifted mask: 36% obeyed (predicted under 30%).
7. Held (27.3%).
8. Gap rule late to grow by 12 ticks, as predicted, but on time to shrink. Equal-spacing reader on time. "No unasked size change in more than 5% of worlds" failed for every reader.
9. Failed said once (73% parked as asked, predicted 85%). Said twice it is 89.7%. Pushes on free knocks 77%, predicted 80%.

### What this says about cognition

The ear does not need the world cut up for it. It needs to know what is not for it, and the only part of the animal that knows is the part that predicts the other source. The price of sharing a floor is silence while that prediction is wrong, so the cost of a word is set by how well the animal knows the beat. This is efference copy turned outward: not "ignore what I am about to cause" but "ignore what I already expect".

In information terms: a forecast knock carries no news, and the ear's 1.84 bits per saying fall to 1.17 on the shared floor (1.51 if the beat were known exactly). The lost bits are the ring's uncertainty about the beat. Known ground, as pointers: insertion and erasure channels in coding theory (an erasure is cheap, an insertion that looks like a symbol is not), the octave error in beat tracking, auditory stream segregation.

### For the Frankenbolt thread

Report and wiring notes: [sphero/ONE_STREAM.md](../../sphero/ONE_STREAM.md). Runtime [docs/frankenbolt/onestream.js](../../docs/frankenbolt/onestream.js) takes pulse times, so it sits behind the frozen tap ear of whole.js without change. Toy: [One floor, two listeners](../../docs/frankenbolt/onestream.html). Not done here: the sensor, and the animal's own pushes, which add pulses that neither the beat forecast nor the words explain. The same rule should apply (a push is forecast by the ring too), but that is a prediction, not a result.

Next question: the 17 points between the ring's forecast and the true beat. The ring knows the tick but not where in it the knock falls, and it is blind for about 6 s after a change. A ring that learns the knock's place inside its tick (a vernier pair, L142) should narrow the window; a word ear that tells the ring which knocks were words would shorten the blindness. Both are tests of the same idea in the other direction.
