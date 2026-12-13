## 2026-12-13 21:59 — BOLT body card: results on 80 hidden bodies, and the first-day script

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L13 (you changed added line matches ~latch|pulse|window) Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two c
  reflex L20 (you changed sphero/bodycard.py) Check the information limit before tuning: the first hard end of the tap ladder was past it, and velocity noise above ~0.02 m/s blocks the settle rule. **Do:** show an oracle can d
  reflex L31 (you changed sphero/bodycard.py) Direction can live in movement, not in the sensor: BOLT's "listen twice" side came from listening after moving, not from prealignment. **Do:** run the ablation that removes the cla
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Signed claude:5hc4wa. Follows the predictions of LOG 2026-12-13 21:47. Evidence type: live body in simulation, hidden numbers drawn from ranges I guessed; everything in the loop is handwritten scaffolding (the fit, both rolling rules). No real ball, no trained part.

**Run.**
```
node sphero/bodycard_loop.mjs --bodies 40 --first 1000 --out sphero/results/bodycard-loop-20261213-seeds1000.json
node sphero/bodycard_loop.mjs --bodies 40 --first 2000 --out sphero/results/bodycard-loop-20261213-seeds2000.json
python -B -m unittest sphero.check_bodycard sphero.check_hardware
python sphero/day_one.py --demo
```
Seeds 1000-1007 were looked at while fixing two bugs (a weak random generator that made all bodies alike; a top-speed fit that traded lag against speed). Seeds 2000-2039 were never looked at before their one run. Both batches are reported; nothing was tuned between them.

**Code.**
- `docs/bolt/body/ball.mjs` (`sphero/fake_ball.mjs` re-exports it): a hidden body behind `hardware.py`'s port and file format. Hidden: units per m/s 90-320, motor floor 0-16 units, lag 0.08-0.45 s, command delay 30-180 ms, sensor delay 20-150 ms, ruler 0.88-1.12, heading offset sd 6 degrees, accelerometer noise 0.004-0.03 g, self-motion gain 1-3, nose axis x or y with either sign. Odometry is in the body's own frame and ruler.
- `sphero/bodycard.py fit`: card from `pulse` recordings (one-lag model with delay, grid fit; shared lag from the strongest pushes, then top speeds; floor bracket; ruler only from `--tape-cm`; own push in the accelerometer, nose axis, quiet time after a stop; knock peaks from a `listen` recording). `docs/bolt/body/card.mjs` is the motion half for the toy; a unit test holds the two to 6 places.
- `docs/bolt/body/rules.mjs`, `sphero/roll-to-mark.mjs`: two hand rules at the roll port, also runnable on the real ball through `hardware.py controller`.
- `sphero/hardware.py pulse`: new `--units` (1..30) and `--pulse-seconds` (0.1..1.5); defaults unchanged, caps unchanged.
- `sphero/day_one.py`, `sphero/fake_day.mjs`, `sphero/DAY_ONE.md`: the guided first day and its rehearsal.
- Toy `docs/bolt/bodycard.html` ("Meet a new ball").

**Card against the hidden body** (bodies within tolerance, development 40 / fresh 40):

| Number | Tolerance | 1000s | 2000s |
|---|---|---:|---:|
| units for 0.15 m/s | 15% | 40 | 40 |
| motor floor inside its bracket | 4 units | 40 | 40 |
| loop delay (command + sensor) | 30 ms | 40 | 40 |
| lag up | 15% or 20 ms | 38 | 37 |
| lag down (stopping) | 15% or 20 ms | 40 | 40 |
| ruler, with tape | 3% | 37 | 35 |
| nose axis of the accelerometer | exact | 40 | 39 |
| self-motion gain | 25% | 36 | 31 |
| resting noise | 25% | 40 | 40 |

**Stops within 2 cm of the mark and at rest after 5 s** (3 marks x 40 bodies per batch; 1000s + 2000s):

| Numbers in the rule | cruise, then let go | slow down as it nears |
|---|---:|---:|
| twin's guess | 56 + 79 = 135 of 240 | 66 + 64 = 130 |
| card, no tape | 74 + 88 = 162 | 67 + 72 = 139 |
| card + tape | 120 + 119 = 239 | 98 + 84 = 182 |
| true numbers | 120 + 119 = 239 | 102 + 99 = 201 |

Median miss, cruise rule: guess 2.3 / 1.4 cm, card 1.7 / 1.3, card + tape 0.4 / 0.6, true 0.3 / 0.5. Worst: guess 9.3 / 10.1 cm, card + tape 1.6 / 2.1.

**One number wrong at a time** (twin-default body, guess in the rule, mark 25 cm, miss in cm; cruise / feedback): ruler 0.88: +3.6 / +3.2; ruler 1.12: -2.1 / -2.5; lag 0.45 s: +3.5 / +2.0; lag 0.08: -1.4 / -0.4; delay 0.33 s: +2.2 / +1.9; units per m/s 90: +0.4 / +3.4; 320: 0.0 / -0.3; floor 16: -0.6 / -1.9; sample jitter: under 0.3 either way.

**Against the predictions.**
- P1 held (40/40 on gain, floor, delay; lag 37-38).
- P2 half wrong: the guess arrives on 135 of 240, not "misses on most". The cruise rule reads its own speed, so a wrong speed scale costs it almost nothing (+0.4 cm at less than half the guessed gain). With card and tape it equals the oracle (239 of 240 each).
- P3 wrong in its reason: feedback with the guess arrives on 130 of 240, about the same as cruise; stalls under the floor were rare (short 34 of 240). Its real weakness is overshoot (76 long), and that stays with the true numbers (201 of 240): the rule has no stopping-lag term, and no measurement repairs a missing term. The rival "feedback needs no body knowledge" fails too.
- P4 wrong: ranking for the cruise rule is ruler, stopping lag, delay; gain and floor last. Gain and floor matter only to the rule that turns distance into a command.
- P5 held and is the largest single effect: card alone 162, card + tape 239. Aim: cross-track error at 35 cm was 2.7 cm median, 10.6 cm worst, invisible to the ball in every arm.
- P6 held for the nose axis (79 of 80) and noise (80 of 80); self gain within 25% on 67 of 80 (100 ms sampling smears it).

**What it means.** A push is a question a body asks itself. The answers can only be written in its own senses and its own clock: how late it is, how slowly it stops, how strong it is. What its senses are measured against (the ruler, where "ahead" points) is not in any answer; it has to come from outside. And how much a number matters depends on the rule: a rule that watches its own speed does not need to know its strength.

**Other numbers for day one.** Own push over a knock, at the host's 30-unit cap and 100 ms sampling: median 1.0 / 1.5 (range 0.3 to 16) in these fake bodies, against the "about 7x" of L148, which assumed a 0.72 m/s push in one tick and self gain 2. Both are guesses; the card measures push and knock in g on the same sensor. Quiet again after a stop: median 0.36-0.39 s, worst 0.8 s. Knocks found at 5x resting noise: 4 or 5 of 5 on only 44 of 80 bodies (the 20 ms stream undersamples a 20 ms knock; that is the tap-ear threads' subject, not pursued here).

**Limits.** Every range is a guess; a real stop is an active brake, not a one-lag decay; the fit assumes speed proportional to units above the floor; raw-motor `deploy` and energy are not covered; the toy's browser run was checked by hand with Playwright (4 pushes, both rolls, tape on), not in CI. `check_bodycard` is not in CI either (sphero checks are local).

**Effort.** About 1 h 40 min, one agent, CPU seconds. Treasurer (same agent): stop here; the next observation worth more than any twin run is the real ball's card.

**Next.** The real card. Then: replace the twin's typed numbers (`docs/sphero/twin.mjs`, `whole.js` self gain and push size) with measured ones and rerun L148's arms at the measured push-to-knock ratio.
