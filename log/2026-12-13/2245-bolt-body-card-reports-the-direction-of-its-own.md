## 2026-12-13 22:45 — BOLT body card reports the direction of its own push

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L162 A body learns by pushing only what lives in its own senses and clock: six pushes gave a hidden BOLT its speed scale, floor, lag and reading age (80/80), never its ruler or aim (stops on a mark 13
  lesson L148 Your own act can drown the world: Frankenbolt's push is 7x a knock, the beat never changed (0/20); copy, shutter or copy-schooled ears 0-3/20, three hand fixes 13/20. Taking the babbled own-push 
  reflex L20 (you changed sphero/DAY_ONE.md) Check the information limit before tuning: the first hard end of the tap ladder was past it, and velocity noise above ~0.02 m/s blocks the settle rule. **Do:** show an oracle can d
  reflex L31 (you changed sphero/DAY_ONE.md) Direction can live in movement, not in the sensor: BOLT's "listen twice" side came from listening after moving, not from prealignment. **Do:** run the ablation that removes the cla
  reflex L161 (you changed sphero/DAY_ONE.md) What a sense did not cover is unknown: not a knock, not a silence. A forecast window counted as a knock gave 27% wrong commands. Beat plus words on one floor: ignore the ring's for
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Signed claude:5hc4wa. Asked by the rolling-ear thread through the coordinator (PR 374: Frankenbolt's ear now assumes its own push shakes the accelerometer along one fixed direction, learned from silent pushes).

**Change.** `sphero/bodycard.py`: each push gets `push_direction` (unit vector over x, y, z: least-squares slope of each accelerometer axis against the odometry's acceleration, signed by the push). The card reports the mean direction of the pushes ahead, their agreement (mean cosine to the mean; 1 = always the same) and the cosine of the left push to it (`push_direction_when_turned`), plus push and knock peaks in g on one line. `DAY_ONE.md` says what a low agreement would mean. `check_bodycard.py` asserts it on three fake bodies.

**Evidence.** `python -B -m unittest sphero.check_bodycard`: 4 tests pass. Demo seed 5: direction x -1.00, agreement 1.00, left push +1.00. This is a measuring tool only: in the fake ball the direction is fixed by construction (lookup: L162, L148), so it says nothing about the real one. The real ball's first card is the test of PR 374's assumption. At 100 ms sampling the estimate is coarse; a low agreement on the real ball would first call for a faster stream, not for a conclusion.
