## 2026-12-13 21:47 — BOLT body card: which twin guesses the first loop rests on (prediction)


Owner 21:44: `RESEARCH: my spheros arrive tomorrow. Check the bolt project for any lessons we can port from new knowledge. Don't go too far in hearing, I want the fundamentals robust`. Signed claude:5hc4wa. Manager, coordinator and Treasurer judgments below come from the same agent (no subagents; the tap-ear and word-ear lines belong to two other threads and are not touched here).

**Reading.** Fundamentals = the first loop a real ball runs: a push leaves the PC, the ball rolls, a reading comes back, the ball stops where it meant to; and it can tell its own push from the world. Every BOLT result so far is twin or replay evidence ([debt](../../debt/research/2026-12-12-bolt-real-floor-trials.md)).

**Lookup.** `bolt sphero calibration`, `calibration probe gain`, `own push latency`. Reused:
- L147 (pillbug): a cost typed wrong on a body card starved the bug; measured on the body it lived. **Port:** BOLT's body numbers (gain, lag, floor, delay) are typed guesses in `docs/sphero/twin.mjs`, `hardware.py` (`pulse` assumes 200 units per m/s) and `whole.js` (`self = 2`). Measure them by the ball's own pushes before any loop.
- L121 (toddler): probe a cue's response to your own action before closing a loop on it. **Port:** the first act on day one is a push made only to watch the reply.
- L148 (Frankenbolt): own push about 7x a knock in the twin; that ratio is the product of two guesses. **Port:** measure push and knock in the same units on the real sensor.
- PR 368 ("a gain weighs evidence, only a gate keeps a silence") and the pillbug's stall: a proportional command that shrinks near the goal can fall under what the motor answers to. **Port:** the card carries a motor floor.
- log 2026-12-09 08:23: a probe recalibrates a frozen part, geometric guesses do not. Same shape here.
- Existing tools reused: `hardware.py` (`pulse`, `listen`), `characterize.py`, `tapear.py place`, `FLOOR_TRIALS.md`. Missing: nothing turns a pulse recording into numbers a controller can use, and no run says which number matters.

**Question.** Which of the twin's guesses does the first loop rest on, and can a handful of the ball's own pushes replace them? Rival: plain feedback on odometry needs no body knowledge at all, so calibration is engineering comfort, not a fundamental.

**Design.** `sphero/fake_ball.mjs` wraps the planar twin as a *hidden body* behind the exact port and JSONL format of `hardware.py`: motor units per m/s, a motor floor (units below which nothing moves), motor lag, command and sensor delay, sample jitter, an odometry ruler error, a heading offset, accelerometer noise, self-motion gain and which accelerometer axis is the nose. `sphero/bodycard.py` fits a **body card** from pulse recordings (4 pushes: 10, 20, 30 units ahead, 30 units left; 0.8 s each) and never sees the hidden numbers. `sphero/bodycard_loop.mjs` then asks the ball to roll to a mark 0.2 to 0.5 m ahead and stop on it within 5 s (the host's window), 40 hidden bodies x 3 marks, with two hand rules (scaffolds at the roll port):
1. **coast**: cruise, cut the motor when the remaining distance equals the predicted stopping distance;
2. **feedback**: speed proportional to remaining distance.
Each rule runs with the twin's **guess**, the fitted **card**, and the **true** numbers (oracle). A one-at-a-time sweep (twin-default body, one number moved to its extremes, guess arm) ranks the numbers. Evidence type: live body in simulation; the body ranges are my guesses and say so in the code.

Scores: true miss in cm at 5 s, arrivals (within 2 cm and at rest), and card fit error per number.

**Predictions.**
- P1. The card recovers gain, floor, lag and total delay within 15% (or 2 units, 30 ms) on at least 35 of 40 bodies.
- P2. Coast with the guess misses by more than 2 cm on most bodies; with the card it arrives on 35+ of 40 x 3.
- P3. Feedback with the guess stalls short on bodies with a floor above about 8 units (the command dies under the floor) and oscillates or overshoots where delay is long; arrivals under half. This would answer the rival: feedback alone is not enough.
- P4. Ranking from the sweep: floor and gain first, delay second, lag third, sensor noise last.
- P5. The ruler error (odometry scale) and heading offset cannot be found by the ball alone: card arms keep a miss equal to the ruler error (up to 12% of the distance) unless the tape measure is typed in. That is the one number the person must give.
- P6. Push loudness over own noise and the nose axis are recovered from the pulse recordings on 35+ of 40 bodies.

Would change my mind: feedback-guess arriving on 35+ of 40 (then calibration is comfort and the checklist shrinks to the ruler); or the card fit failing at 100 ms sampling (then day one needs a faster stream before anything else).

**Treasurer (same agent).** Cheapest credible alternative: a written checklist only. Chosen: about two hours, one twin experiment plus the script, because a checklist cannot say which number matters and an untested analyzer would meet the real ball cold. Stop after one results pass; no tuning of the rules to raise arrivals.
