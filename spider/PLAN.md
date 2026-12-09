# Plan: a spider that spins an orb web (2026-12-08)

Owner, 12-08 22:29: "Another experiment I was cogitating is a spider that builds spider webs." Shaped as mini skill schools that compound
(owner, 22:31): every behaviour is a small part on the shelf, joined through the field port, reused by later creatures.

## The web in three behaviours
1. **Radii**: from the hub to the frame and back, filling the widest gap each time. Walk-to-a-light = the shelf eye + steer (reused).
   Which gap: hand rule now, **GAP** school next.
2. **Capture spiral**: from the frame inward, keeping a spacing from the last turn on the right. **KEEP** school (new).
3. **Stop**: the free zone round the hub (hand sequencer).
Threads are taut: radii straight hub-frame, the spiral straight between glue points where it crosses a radius.

## Steps
- [x] World, sensors, sequencer, hand rules (`spider/web.py`); hand-rule probe on 10 frames (LOG 12-08 23:39).
- [x] KEEP school (LOG 12-09 00:04, 00:44): v1, v2, summed control, bigger cell, curriculum; `keep_c13_avg_s3` ready (1 of 3). KEEP school, 3 seeds, averaged links, mixed density (`spider/keep_school.py`); closed-loop test at 0.5x, 1x, 2x, 3x (`spider/keep_eval.py`).
- [x] Toy page `docs/spider/`: watch the web being built, the parts named on screen; change the frame, spacing, part seed.
- [x] GAP school: a ring part on the hub's touch ring that lights the middle of the widest gap. **Failed** (LOG 2026-12-09 07:47, 08:50):
      port columns 0/6, eye-style ring 0/4 in the web (webs bundle), the bare CHOOSE skill 0/4. The hand pick stays. Next: a bistable shape,
      or choosing by the body (turn at the hub until the first gap wider than a mark).
- [ ] Auxiliary spiral (outward, temporary) and its removal; a web on a frame with a bridge line.
- [ ] The web as a skin: prey lands, the threads shake, the drum-skin idea (`walk/tentskin_drum.py`, a heat kernel on the web's own graph)
      tells the spider where; the shelf eye walks it there.
- [ ] A body with legs (library legs walking on threads) instead of the kinematic point.
