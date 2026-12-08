## 2026-12-08 13:14 — Seeing bug from the library: vision parts (bearing, steer) shelved and composed

(Stamped 13:14; the arena runs finished at about 13:35, and this entry was written then.)

The vision thread (branch `claude/project-thread-z5v2gt`, PR 36, not merged yet) asked for its parts to be shelved and used in a bug after D.

**Shelved** (`python library/vision.py import`, copied from that branch's `vision/runs/`): bearing v3 s1–s3 (`bearing_s<seed>_mir`, run
as a mirror-paired ring) and steer s1–s3. They are older-style ribbon parts with trained input gains and read-outs. So they sit on the shelf as
kind `module`, with `library/vision.py` as their runtime (a copy of the wiring in the vision thread's `vision/seebug.py`). The eye's output does cross as a field-port arrow.
Ready as judged by the vision thread; I did not re-score them.

**Composed.** Stage `VC` of `library/arena.py`: library clock + wave, library cord (any seeds), eye ring of 12 → bearing → steer in place of
eyes + seek, old legs (seed 2 or 3, since the library legs are weak, LOG 12:41). Bearing and steer seeds are drawn separately at random.
Same food arena (but seen all round: the eye ring sees behind too, the old two eyes only ahead), 8 mixes × 10 worlds.

| Bug | 4 seg | 8 seg |
|---|---|---|
| **Seeing bug (VC)** | **13.45** (12.8–15.0) | **10.8** (9.5–13.2) |
| C (eyes + library seek, old legs) | 15.6 | – |
| A (old seek, old cord) | 15.4 | 8.1 |
| hand rules | 13.8 | 7.1 |
| old bug | 12.9–15.0 | 8.2–9.5 |

- Every one of 16 random seed mixes eats; the worst mix (9.5 at 8 segments) still beats the hand rules.
- At 8 segments the seeing bug is the best bug so far (10.8 against 8.1–9.5). At 4 it is 2 below the library seek, near the hand rules.
  A guess: seeing all round helps a long body that turns slowly; at 4 segments the eye ring's extra joins (bearing → arrow → steer → cord, one tick each) cost more than it gains. Not tested.
- Not run yet: the seeing bug with library legs (stage VD); it will share the legs' weakness.
