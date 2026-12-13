# A tap language for people and both balls

The owner's goal (12-12 22:00 and 22:33) is a language of knocks that a person, the SPRK+ and the BOLT can all use. A ball speaks by short motor thumps and hears through its accelerometer. A person knocks on the table. **Design rule: it must be readable by the worst listener and producible by the clumsiest speaker** (a person, about ±50 ms timing).

Everything below comes from the simulated tap twin (`sphero/tapear.py`, `docs/bolt/tapear.js`). None of it has been checked on a real ball yet (`sphero/FLOOR_TRIALS.md`).

## What the twin says so far

| Question | Result | Source |
|---|---|---|
| Is the knock heard? | Learned ears hear 67–92% of knock pairs, depending on the sensor. They almost never give a false command (97–100%). | log 2026-12-12 21:35, `docs/bolt/ear.html` |
| How many letters (gaps between two knocks)? | Clean sensor: about 7 letters (gaps 0.20, 0.35, 0.50, 0.70, 0.95, 1.15, 1.40 s). Halfway (d = .25): 4–6. Toddler sensor: 0, because whole knocks go missing; timing is not the problem. | log 2026-12-12 22:38 |
| Can a learned reader read words (gap sequences)? | The fly rhythm reader hears quick pairs. It hears spaced pairs (0.72–1.0 s) only 38–57% of the time, because its long response ends near 0.84 s. It is tied to tempo. | log 2026-12-13 01:15 |
| Where did the knock come from? | Listening once, then again after rolling across, gives the side with 0 wrong out of 461 answers across 7 ears and 4 placements. It answers 43–72% of the time on a rocking sensor and 7% on a clean one. The side comes from the second listen, read against the body's known orientation. | log 2026-12-13 02:21, Codex log 2026-12-12 23:55 |

## The trade the twin shows

A sensor that rocks loses knocks, and so loses letters. But the rock is also what points back to the source. On the twin, the clean sensor has the most letters and no sense of direction. The rocking sensor has direction but drops knocks.

## Working design (not yet tested)

1. **Few letters, spread wide.** Start with three gaps: short 0.25 s, middle 0.6 s, long 1.2 s. That stays inside the clean alphabet even for the worst listener's timing. The long letter is outside the fly reader's range on purpose, so a learned reader has to be schooled for it, or the reader is slowed by its clock.
2. **Every word is said twice.** The repeat gives a listener that drops knocks a second chance. A listener that rolls across between the two sayings also gets the second listening position, which tells it where the speaker is. One rule serves both reliability and direction.
3. **Words are short gap sequences** (2–3 letters). The first words are "here" (come to me), "stop", "again" (please repeat), and "me" (a ball names itself by its own letter).
4. **A ball's thump** is the next twin to build: a short motor jerk, felt by the other ball through the table. It must reach the same ears that hear human knocks.

## Next tests, in order

- The thump twin: can a ball say the three letters, and does the other ball hear them at the rates in the table?
- Words said twice: does repetition lift the toddler sensor's letters above 0?
- A listener that rolls between the sayings, with odometry error and without the assumed starting orientation (the scaffold the listen-twice bench still relies on).
- Real recordings on arrival day: `sphero/FLOOR_TRIALS.md`.
