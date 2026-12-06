# Mirror school: push-pull twin vs single cell. Predictions written before any training (2026-12-05 18:20)

Owner: "adding a mirrored version of the volumes to try to transpose the curl skill to stretch skill"; chose "push-pull twin, run here".

Setup:
- 2-D tentacle, redesigned muscles, 8 segments. A learned shared cell drives the muscles; there is no hand-written brain.
- Inputs per segment: own angle and speed, the tip-to-target error in that segment's frame (sideways and along), place along the arm, and messages from both neighbours.
- **single** (196 numbers): one cell drives both muscles of its joint.
- **twin** (183 numbers): one unit per muscle. The R unit sees the world as it is; the L unit sees it mirrored (angle, speed and sideways error negated) and runs the same rule. Each chain passes its own messages.
- Practice: two targets per run, LEFT side only, 0.55–1.15 m from the base, held 2 s each.
- Training: evolution strategies (16 antithetic pairs), with keep-if-better on 12 fixed check runs every 20 generations. Seeds 1–3.

Exams, 30 targets each, every one after a practised curl (1.5 s), then 3 s on the exam target, scored over the last 1 s:
- left 0.8 m (practised);
- right 0.8 m (mirror);
- far 1.45 and 1.55 m, both sides (stretch out of a curl);
- near 0.35 m (tighter curl than practised).

Measures: share within 10 cm, and the median error.

Predictions:
1. Mirror side: twin keeps at least 70% of its left success on the right in 2 of 3 seeds. single keeps under 30% in 2 of 3. (By construction the twin should be close to mirror-symmetric.)
2. Stretch (the owner's question): twin is better than single at 1.45 / 1.55 m (median error lower) in 2 of 3 seeds.
3. Near 0.35 m: both under 30% within 10 cm.

A pilot (300 generations, seed 1, both arms) runs first to check that learning happens at all. If the budget changes after the pilot, that is noted here before the main runs.

**Pilot (18:45):** both arms learn slowly. After 300 generations, seed 1:
- single: check error 27 cm (near 0.35 m: 67% within 10 cm);
- twin: check error 53 cm.

**Budget for the main runs, fixed now:** 600 generations, seeds 1–3, both arms, trained in resumable chunks. Predictions unchanged.

## Change of design (18:35, owner: mirror "along the eigen vectors", and "scaling by eigen values" as a dial)

The left-right twin is dropped: it can only turn curl-left into curl-right.

New plan:
1. Train only the **single** cell, on curling only (as above), 600 generations, seeds 1–3.
2. Find the curl direction by function: per site and tick, the gradient of the bend command (aR − aL) with respect to the cell's 12 hidden units, against the gradients of everything else it outputs (co-contraction, messages). Take the top generalised eigenvector v.
3. Dial: while the arm runs, the hidden activity along v is scaled by s ∈ {−1, −0.5, 0, 0.5, 1, 1.5, 2}. Control: a random direction at s = −1 and 0.
4. Exams, 20 targets each, after a practised curl: left 0.8 m (practised), far 1.5 m (needs stretching), near 0.35 m. Measures: within 10 cm, median error, and how curled the arm ends (|sum of joint angles|).

Predictions:
- E1. s = 0.5 / 1.5 / 2 change the curl smoothly: mean curl on the practised exam ranks s 0.5 < 1 < 1.5, in 2 of 3 seeds.
- E2. s = 0 hurts the practised exam more than the random direction at 0 does, in 2 of 3 seeds (the direction matters for the skill).
- E3. **The owner's question:** at s = −1 the arm curls less than at s = 1 in 2 of 3 seeds, AND does better on the far exam than s = 1 in 2 of 3. My expectation is that E3 fails: flipping a bottleneck direction breaks the skill rather than inverting it (the foundation work's "bottleneck, not container").

## Mirror and combine; the floor arm in water (19:20, owner: "put the mirrored at the bottom in water", "you shouldn't just mirror, should mirror and combine", chose "floor arm runs the blended cell")

**Blend:** in every segment, the trained cell (s = 1) and its eigen-mirrored copy (s = −1) run side by side, each with its own chain of messages. The muscle commands are mixed: (1 − w) × original + w × mirrored. w = 0 is the original, w = 1 the mirror. The sweep is w ∈ {0, 0.25, 0.5, 0.75, 1}, using the same exams as the dial plus right 0.8 m.

**Floor arm:** the same 8-segment arm stands on the floor (base 0.4 m, pointing up), in water: the segments are weightless, with drag. Targets are measured from straight up. The cells were trained hanging, in air, never on the floor or in water.

Predictions, seeds 1–2 (seed 3 has not finished training):
- B1. Hanging, in air: w = 0.5 curls least (curl sum lowest) of all w, in 2 of 2 seeds.
- B2. Hanging, in air: w = 0.5 is better on the far (stretch) exam than w = 0, in 2 of 2 seeds.
- B3. Floor, in water: the original cell (w = 0) still reaches at least as well as w = 0.5 on the practised-side exam. The segment-frame inputs should make the cell orientation-free, and water removes the gravity it learned to fight.
- B4. Floor, in water: some w > 0 beats w = 0 on the far exam in 2 of 2 seeds.

### Results (19:35), seeds 1 / 2, 20 targets per exam (median error; curl = |sum of joint angles|)

Hanging, in air:

| w | left 0.8 (practised) | right 0.8 | far 1.5 | near 0.35 | curl, practised |
|---|---|---|---|---|---|
| 0 | 14 / 11 cm | 30 / 54 | 42 / 49 | 28 / 16 | 3.9 / 3.7 |
| 0.25 | 74 / 48 | 118 / 97 | 55 / 32 | 114 / 107 | 2.5 / 1.5 |
| 0.5 | 97 / 110 | 110 / 108 | 78 / 42 | 134 / 135 | **0.17 / 0.06** |
| 1 | 209 / 210 | 110 / 125 | 215 / 213 | 160 / 162 | 1.7 / 1.6 |

Floor, in water:

| w | left 0.8 | right 0.8 | far 1.5 | near 0.35 (within 10 cm) |
|---|---|---|---|---|
| 0 | 18 / 33 cm | 21 / 19 | 78 / 24 | 20 / 9.5 (25% / 55%) |
| 0.25 | 67 / 79 | 17 / 19 (30% / 10%) | 59 / 26 | 40 / 39 |
| 0.5 | 125 / 109 | 73 / 111 | 93 / 66 | 127 / 138 |
| 1 | 113 / 209 | 211 / 212 | 196 / 228 | 167 / 163 |

- **B1 held:** the 50/50 blend cancels the curl, and the arm goes straight (curl 0.06–0.17).
- **B2 failed (1 of 2):** straight is not the same as reaching far. The blended arm stops aiming.
- **B3 held:** the original cell works standing on the floor in water about as well as hanging in air, and better on its unpractised right side (19–21 cm vs 30–54). The segment-frame inputs make it orientation-free, and water removes the gravity.
- **B4 failed (1 of 2).**

## Two arms in the toy (19:55, owner chose "original + blend dial")

10 games × 60 s in water, mixed objects, 8 segments, claim rule, mouth at (0.75, 1.3); two-arm runs use a roof arm plus a floor arm (both at x = 0); two/duo.mjs:

| setup | eaten | points | knocked away | arms touching (s) |
|---|---|---|---|---|
| hand-written, roof only | 82 | 107 | 31 | – |
| hand-written, roof + floor | 77 | 106 | 0 | 100 |
| cell, roof only | 68 | 88 | 10 | – |
| cell, roof + floor (w = 0) | 50 | 68 | 0 | 122 |
| cell, roof + floor (w = 0.25) | 81 | 111 | 0 | 173 |
| cell, roof + floor (w = 0.5) | 38 | 50 | 1 | 227 |

- A floor arm stops losses below.
- The arms share one vertical line and touch each other a lot. Imagination coordination (6× less touching in the earlier two-arm test) has not been added for the cells yet.

**Seed 3** stopped at generation 120 (the owner redirected); its state is saved and can be resumed.
