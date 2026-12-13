## 2026-12-13 22:20 — Rolling tap ear results: the copy alone teaches a shutter, listening across the own push hears

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L13 (you changed added line matches ~latch|pulse|window) Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two c
  reflex L20 (you changed sphero/check-rollear.cjs) Check the information limit before tuning: the first hard end of the tap ladder was past it, and velocity noise above ~0.02 m/s blocks the settle rule. **Do:** show an oracle can d
  reflex L31 (you changed sphero/check-rollear.cjs) Direction can live in movement, not in the sensor: BOLT's "listen twice" side came from listening after moving, not from prealignment. **Do:** run the ablation that removes the cla
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Results for the prediction entry LOG 2026-12-13 19:20. Signed claude:sm4d58. Evidence type: frozen learned ears and a calibration step in the live simulated body (movement changes the next sensation); no real ball.

**Reuse (lookup).** L11 (range of levels, stationary lessons kept in every batch), L20 (oracle before schooling: done late, see school 4), L101, now L148 (a copy must not need its size: the step that worked is free of the push's size), field ear form and stationary twin of `sphero/tapear.py`, Skin and the planar twin of `docs/frankenbolt/whole.js`, the animal's own babbling preface (12 silent pushes, already there for the `subtract` arm).

**What was run.** All ears: 5,000 steps, seeds 11, 29, 47, 16 rolling lives plus 8 stationary recordings per batch at one level (0 to 1), 16 points for the first quarter then 8 to 48 jittered points, density-averaged links. Lives from `node sphero/rollear_world.cjs` (12,600 per school, seeds 500000+, kept out of the repo). I planned 3,000 steps and ran 5,000, the frozen ear's budget.

| School | Lessons | Ears | In the animal (arm naive, both edits on time of 20) |
| --- | --- | --- | --- |
| 1 hidden body | lift drawn per life, a knock on 45% of pushes | copy, nocopy | 0 at level 0 and .25; hears 183 to 220 of 220 own pushes |
| 2 known body | lift 0, same knocks | copy, nocopy | 0; 124 to 220 of 220 |
| 3 independent knocks | knocks no longer depend on pushes (lift 0) | copy, nocopy | 0 to 3; copy ears hear 1 to 7 of about 150 own pushes, but only 5 to 7 of 15 knocks |
| 4 place | as 3, each point also gets its nose component (lift 0 and hidden) | copy, nocopy | 0 to 1; 0 to 96 of about 170 own pushes, 5 to 11 knocks |
| 5 across | as 3 with hidden lift; the own-push direction is taken out of the sensor for 1.4 s after each push | copy, nocopy | **17 to 20 at level 0**, 12 to 16 at .25 (table below) |

**Why schools 1 and 2 failed: the lessons taught a belief.** I put a knock on 45% of the school's pushes, to give many lessons of the locked animal's case. The ears learned exactly that statistic: at a push they answer about .5, with or without a knock (trace in the 19:20 work, `hidden_copy_s11`). It is the animal's own trap one level down: a sense whose evidence is tied to the act learns to expect the world to agree with the act. A school for telling self from world must make the world independent of the act.

**Why schools 3 and 4 failed: the copy teaches a shutter in time.** With independent knocks the copy ears stop calling a push a knock, and cutting the copy at test brings every push back (220 of 220, three seeds), so they do use it. But they use it to stop listening: recall of a knock 0.1 to 0.3 s into a push is 0.15 to 0.35 (frozen 0.8, then 0.1 to 0.3 for the next 0.4 s). The animal's knocks arrive on its own push tick once it is locked, so a shutter leaves it deaf where it matters (bits on push ticks 0.00 to 0.07). An oracle that only watches the up axis keeps 0.86 to 0.93 through the whole push at level 0 (300 lives), so the information is there. Telling each point where it sits (school 4) did not let the field find it: recall in the push stayed 0.2 to 0.5. My reading: every point of a direction field hears a share of the push through its own squashing, and removing one direction needs a signed sum across the whole sphere, which a neighbour mean does not make.

**What worked: a shutter in space.** The push shakes the sensor along one direction; a knock rings mostly across it. `Whole` option `across`: the main axis of what the 12 silent pushes did to the sensor (power iteration on their 3 by 3 second moment) is "me"; for 1.4 s after each push the ear is given the sensor with that direction taken out. No waveform, no gain, no timing: the arm `subtract` of 19:01 removed a remembered trace and left residue as big as a knock. `across: 'always'` is worse (7 to 13 of 20): the nose axis carries part of the knock's rock, and at rest there is no reason to give it up. So the command still matters, as the gate.

Whole animal, plain wiring, self gain 2, rumble .03, lift 0 (the animal's own Skin). On time of 20, reference worlds 31001+ / fresh worlds 41001+:

| Ear | level 0, plain | level 0, across | level .25, across | own pushes heard, level 0 across | bits on push ticks, level 0 |
| --- | --- | --- | --- | --- | --- |
| frozen (hard s11) | 0 / 0 | 14 / 17 | 9 / 9 | 6 of 74, 1 of 61 | 0.73 / 0.79 |
| range (mix s11, at rest) | 0 / 0 | 15 / 18 | 13 / 12 | 4 of 68, 1 of 63 | 0.70 / 0.86 |
| across + copy, seed 11 | 0 / 0 | 18 / 19 | 13 / 12 | 1 of 66, 0 of 62 | 0.83 / 0.88 |
| across + copy, seed 29 | 0 / 0 | 18 / 19 | 13 / 16 | 1 of 67, 1 of 60 | 0.81 / 0.84 |
| across + copy, seed 47 | 0 / 0 | 17 / 20 | 13 / 15 | 2 of 69, 0 of 60 | 0.76 / 0.83 |
| across, no copy, seeds 11, 29, 47 | 0 / 0 | 17, 15, 15 / 18, 18, 18 | 12, 16, 13 / 9, 11, 12 | 1 to 4 of about 66 | 0.76 to 0.87 |
| copy ears with the copy cut at test | | 15 / 18 (all three) | 16, 14, 14 / 11, 12, 12 | | |
| ceiling: deaf to itself, the six new ears | | 19 / 19 to 20 | 15 to 17 / 16 to 17 | | 0.84 to 0.86 |
| hand trio of 19:01 (shutter, memory, late motor) | | 13 | 9 | | |

**Against the bar.** Level 0: met by all three copy ears on both world sets (17 to 20, bar 16). Level .25: not met; 13, 13, 13 and 12, 16, 15. The animal with its own motion kept out of the sensor reaches 15 to 17 there with the same ears, so about 3 worlds of 20 are lost to self-motion and the rest to the gap reader on a noisier pulse train. Level 1 stays out of reach (ceiling 3 to 9). At rest (tapear exam, seed 9000, 80 pairs per level, 16 points; pairs right at levels 0, .25, .5, .75, 1): new copy ears .93/.89/.95/.86/.70, .94/.91/.94/.85/.68, .94/.90/.96/.89/.70; frozen hard ears .91/.76/.75/.54/.38, .94/.81/.81/.74/.55, .81/.44/.66/.63/.54. No false command in 94 to 100% of recordings against 87 to 100%. Not worse at any level.

**Deaf after a push** (one push, one knock at a set age, 30 fresh lives per age, the true push direction given). Frozen ear, plain: 0.10 to 0.30 from 0.3 to 0.6 s, back to 0.77 at 0.8 s, and 1.9 false knocks per push. Frozen ear across: 0.93 or more at every age, 0.23 false per push. New copy ears across: 0.93 to 1.00 at every age, 0.10 false per push. At level .25 the new ears dip to 0.73 to 0.87 in the first 0.3 s. So the deaf time is gone at level 0 and is a dip of about a fifth at .25.

**Assumptions varied** (fresh worlds, across, level 0 / .25, copy ears): self gain .25, .5, 1, 4: 19, 19, 20 / 13 to 15 at every gain (the step does not need the size). Lift +.3, -.3, and +.3 at gain 4: 18 to 20 / 11 to 16 (the babbled axis follows the lift: 0.957, 0, 0.289 in the toy). Points 8, 32, 48: 18 to 20 / 12 to 15. Fresh beats (three stretches of 8, 12, 16): ring size right at the end of 60 of 60 stretches at level 0 and 49 of 60 at .25 (deaf arm of 19:01: 56 and 49). **Rumble breaks it**: at .09 g per m/s (three times the guess) 1 to 3 of 20 at level 0. Rumble is the same in every direction, so no direction can be given up to remove it; it needs its own cue (it scales with speed, which the body knows).

**Predictions against results.**
1. Copy ears under 5% of own pushes and 16 or more at level 0; 12 to 16 at .25. Wrong for the copy alone (schools 1 to 4). Right only behind the across step: 0 to 3% of lone pushes, 17 to 20, and 12 to 16.
2. Nocopy as good as copy at lift 0 because geometry is enough. Wrong in an instructive way: the geometry is enough, but no learned field found it (schools 1 to 4, with or without the copy); given as a calibrated step it is enough for the frozen ear too.
3. Cutting the copy brings the false knocks back. Right for school 3 (220 of 220). Behind the across step the copy only adds 1 to 3 worlds of 20 at level 0 and nothing clear at .25.
4. Deaf time under 0.2 s. Right with the across step (none); wrong for the copy alone (0.4 s of learned deafness).
5. At rest within 5 points of the mix ear: better than both old ears.
6. Bits on push ticks at least half the deaf arm's: 0.76 to 0.88 against 0.84.

**A fault in my control, found by the replay check.** The browser runtime handed the motor command to ears schooled without it, through input weights that were never trained. `sphero/check-rollear.cjs` showed JS and Python apart by up to 0.27 for those ears only. Fixed in `docs/bolt/tapear.js` (a nocopy ear never gets the command) and the nocopy rows of school 5 were rerun; before the fix one nocopy seed looked broken (3 and 5 of 20), after it 15 and 18. The whole-animal rows of the nocopy ears of schools 1 to 4 in the partial files carry the fault and are not used above; their Python scores do not (school 3 nocopy seed 11: 286 false pulses at the onset of 730 pushes).

**Scaffolds that remain.** The across step is a calibration written by hand (power iteration on 12 babbled pushes, a fixed 1.4 s). The gap reader and the ring are the 19:01 animal's. The lift model (own acceleration tilts along one fixed direction) is an assumption; a real ball that rocks along a curve in sensor space would need two directions or a learned forward model. Nothing was measured on a real ball.

**Files.** `sphero/rollear.py`, `sphero/rollear_world.cjs`, `sphero/rollear_exam.cjs`, `sphero/check-rollear.cjs`, `sphero/results/rollear/` (whole.json, deaf.json, exam-rest.json, checkpoints of all five schools, partial files of the failed ones), `docs/frankenbolt/rollear-weights.js`, `docs/frankenbolt/whole.js` (options ear, lift, points, wake, across), `docs/bolt/tapear.js` (command and place inputs), toy `docs/frankenbolt/rollear.html`.

**Next.** (1) A rumble cue: the body knows its speed, so the expected noise level is a second thing the copy can carry. (2) Learn the across step instead of writing it: a field whose points are joined to their mirror point across the nose would form the signed sum a neighbour mean cannot. (3) Level .25 is now limited by the gap reader on a thinner pulse train, which is the Frankenbolt thread's port.
