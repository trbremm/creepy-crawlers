# One knock stream for the beat ring and the word ear

Sub-research of "Finish Frankenbolt" (2026-12-13, claude:rqoi0l). Question: how can one pulse stream feed both the beat ring and the four-word ear with no outside framing, and what does that cost in wrong commands?
Log: [predictions](../log/2026-12-13/1918-one-knock-stream-for-the-beat-ring-and-the-word.md), [results](../log/2026-12-13/1931-one-knock-stream-results-a-forecast-beat-and-a.md). Toy: [One floor, two listeners](../docs/frankenbolt/onestream.html). Nothing is trained.

## Answer

1. The ring's forecast removes the beat for the word ear: a pulse in a tick where the ring expects a knock is not there for the ear.
2. On what is left, a word is at least four of its five knocks **and silence for 1.28 s before and after** (longer than the longest gap plus tolerance). That silence is the frame.
3. The ring reads the beat from any three pulses equally spaced by 8, 12 or 16 ticks, whatever lies between them, and believes a doubled spacing only after two unmet forecasts.

On 120 never-seen worlds (3 batches of 40, 80 s each, 8-12-8 beat, 5% lost knocks, a false pulse every 30 s):

| | Obeyed | Wrong command |
|---|---:|---:|
| Supplied framing (1,014 sayings) | 91.9% | 0 |
| One stream, this ear | 58.6% | 0.1% |
| One stream, this ear, true beat known | 75.7% | 0.1% |
| One stream, any 4 of 5 knocks | 46.1% | 48.5% |
| Stop and here said twice, supplied (726 requests) | 99.2% | 0 |
| Stop and here said twice, this ear | 77.5% | 0.3% |

The whole animal (ring, planar twin, parked flag) with stop and here said twice in turn is parked as asked 89.7% of the time (supplied framing 99.5%) and pushes on 77% of the knocks it is free to follow (84.6%).

The cost is silence, not wrong commands. A word said while the ring's size is not the beat's is obeyed 20.5% of the time and never wrongly (0 of 161).

## What to keep in mind when wiring it

- **Never let an ignored moment count as a knock.** The first design let a contact inside the forecast window stand in for a hit: 27% wrong commands. A forecast may remove evidence, not add it.
- **Leniency and insertions are the same hole.** An ear that survives one lost knock is completed by one extra knock. Here and stop share three knocks. Keep 4 of 5 only behind the silence rule.
- **A pause reads as a lost knock.** "Stop, 1.8 s, stop" contains "again" with its middle knock missing. The silence on both sides has to beat the longest gap, and a repeat's pause has to beat the silence (1.5 s or more).
- **Exact spacing for the beat.** One tick of slack in the equal-spacing reader drops the ring from 88% to 53% of knocks forecast while people talk.
- **Speakers must leave room.** A saying every 3 to 5 s is obeyed 33% of the time.
- **Mask width is a dial**: 200 ms (the forecast tick) is the best of 80 to 600 ms.

## A graded gain (log 2026-12-13 21:13 and results)

Owner's question: can a multiplier raise gains in interesting moments and lower them in boring ones? On 1,029 never-seen sayings: a gain used on everything obeys 31.7% (hard window 56.4%), because the leftovers of the beat knocks add up inside the silence. A gain for the word's own knocks plus a hard gate for the silence obeys 61.4% with 0.3% wrong. **A gain weighs evidence; only a gate keeps a silence.** The ring's confidence as the slow factor added nothing clear. `OneStream.EARS.softHitSure` is that ear.

## Use

```js
// pulses: [{t: ms}], rows: [{t: tick, pred: bool, n: ring cells / 2}] from the ring
const commands = OneStream.listen({pulses}, {need: 4, closed: true, before: 1280, after: 1280,
  windows: OneStream.masks(null, rows, 'forecast', 200)});      // or OneStream.EARS.forecastLong(world, rows, 200)
const brain = OneStream.READERS.lagOct();                        // drop-in for Franken.Brain('position')
```

`listen` answers `after` ms after a word's last knock and uses the past only. `docs/frankenbolt/floor.js` shows it running tick by tick.

Replay: `node sphero/onestream.mjs out.json` (2 minutes, all tables), `node sphero/check_onestream.mjs` (5 s).

## Not done here (owed to the whole animal)

- The sensor and the frozen tap ear: pulses here are ideal times with 5% drops, 120 ms merges, 30 ms jitter and a false pulse every 30 s.
- The animal's own pushes. A push adds pulses that neither the beat nor a word explains. The parent study (log 19:01, L148) found the push 7 times louder than a knock, and that the animal must listen on one tick and push on the next. With that arrangement the push falls in a tick the ring also knows, so the same window rule may cover it. That is a prediction.
- 17 points sit between the ring's forecast and the true beat: the ring knows the tick, not the place of the knock inside it, and it is blind for about 6 s after a beat change.
- Scaffolds that remain: the forecast window, the silence rule, the equal-spacing reader and its two-miss rule are all handwritten.
