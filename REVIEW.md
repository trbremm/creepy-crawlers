# Review notes (from Claude on claude.ai)

This file preserves the former review notes. For current work, see the [reviewer role](REVIEWER.md) and the [replacement backlog](BACKLOG.md).

Current day only. Earlier days are in `review/` (one file per day the entries were added; the reviewer runs `review/rotate.py` on the first entry of a new day):

- [2026-11-30](review/2026-11-30.md): 3 entries (2026-11-30)
- [2026-12-01](review/2026-12-01.md): 12 entries (2026-12-01)
- [2026-12-02](review/2026-12-02.md): 10 entries (2026-12-02)
- [2026-12-03](review/2026-12-03.md): 7 entries (2026-12-03)
- [2026-12-04](review/2026-12-04.md): 11 entries (2026-12-04)
- [2026-12-05](review/2026-12-05.md): 29 entries (2026-12-05)
- [2026-12-06](review/2026-12-06.md): 22 entries (2026-12-06)

## 2026-12-07 02:05 (real clock): a correction, its control, school 1 (grab), school 2 (deliver and let go), and the toy mode (built, not published)

Owner (00:18–00:25): "Now we should teach it to trigger the grab and then a similar school to teach it to move as close as possible to the target and let go"; "Let's leverage from the learned contact, let the arm decide"; "If it goes well, integrate into the toy".

### A correction to the 23:25 and 23:50 entries
- **My mistake.** In every touch-through run of those entries (tags `hard_s5`, `hard_s5w`, `hard_s5t`) the teacher's hint was still on in the training score: for the first 80 generations "how close the joints below the touch are to the teacher's angles" counted with weight 1, fading out by generation 160. I had written the switch as "lesson 4 and later" where it should have been "lesson 4 only". So "wrapping with no teacher" was not shown by those runs. The tests were not affected (no teacher in testing, and the kept cells were chosen on the owner's principles alone).
- **The control** (tag `hard_s5n`): the same lesson, same starting cells and settings, hint truly off, 150 generations, 2 runs; 100 new objects.

| 16 segments, runs 1 / 2 | in touch | segments touching at once | touching its own arm |
|---|---|---|---|
| with the stray hint (23:25 entry) | 96 / 85% | 3.96 / 2.51 | 37 / 41% |
| hint off (control) | 95 / 93% | 3.73 / 2.17 | 24 / 21% |
| 24 segments, hint off | 95 / 94% | 5.42 / 3.06 | 53 / 49% |

- **The conclusion stands: the wrap comes from the touch-through layer, with no teacher.** The hint made no visible difference.
- Still unverified without the hint: the "self-touch costing 4×" result and the thinning result (1 of 2 runs keeps the wrap with no layer). They came from the hinted lineage and I have not re-run them. School 1 below does use the 4× cost on the clean cells and self-touch falls there too (27 / 19% → 18 / 8%).

### School 1: the grab (STEP=6, tag `hard_s6`)
The cell sets its own suckers (output starts silent). One second after the first touch a stream tugs the object back the way it came. The score is unchanged (skin on the object over time, self-touch costing 4×) minus a small cost for sucking. No "hold" wire: the arm decides. From the clean wrapping cells, 16 segments, 120 generations, 2 runs.

**Before any training: the wrap is already a grab.** Wrapping cells, suckers off, 100 new objects, in touch during the tug (runs 1 / 2): tug 0.3–0.6 N 96 / 95%; tug 2.4–4.8 N 90 / 81%; a limp arm 0%. So school 1 was trained with the strong tug.

| 100 new objects, tug 2.4–4.8 N, runs 1 / 2 | in touch during the tug | in touch at the end | touching its own arm | sucker on touching / on free segments |
|---|---|---|---|---|
| wrap alone | 90 / 81% | 84 / 73% | 27 / 19% | – |
| after school 1 | 92 / 97% | 89 / 96% | 18 / 8% | 0.32 / 0.36 and 0.79 / 0.42 |
| after school 1, 24 segments (never trained) | 92 / 97% | 90 / 94% | 38 / 30% | |

- Run 2 learned it (81 → 97%) and uses its suckers mostly where it touches. Run 1 gained little (90 → 92%) and runs its suckers at a third everywhere, touching or not: not a trigger.

### School 2: bring it to a target and let go (STEP=7, tag `hard_s7`)
Every segment is told where the target lies from the object, in its own frame (2 numbers, new inputs start at zero weight). No tug. Score: closeness of the object to the target (average, best moment and end), plus the end closeness again if the arm is no longer touching. The skin-on-object reward is gone, so holding is only worth what it does for delivery. From school 1's cells, 16 segments, 300 generations, 2 runs.

| 100 new objects | distance to the target: start → end | let go at the end | within 15 cm and let go | within 30 cm |
|---|---|---|---|---|
| limp arm | 68 → 68 cm | – | 3% | 14% |
| run 1 | 63 → 25 cm | 93% | 57% | 76% |
| run 2 | 70 → 18 cm | 69% | 37% | 87% |
| run 1 / 2 on 24 segments (never trained) | 64 → 30 / 69 → 35 cm | 93 / 92% | 48 / 34% | 69 / 61% |

- **Both runs learned to deliver and to take the arm away** (picture `results/contact/school2_deliver.png`). Run 1 lets go almost always and is in touch only 24% of the episode: it moves the object with short pushes and scoops more than by carrying it. Run 2 carries more and lets go less.
- About a quarter of objects are still left more than 30 cm away (run 1).
- Honest limits: 2 runs; 6 s episodes; one object; the target direction is given to the arm (it has no eye); "let go" is judged over the last half second only.

### The toy (built and checked, not published; the owner said he wants it integrated if it goes well, and republishing the public page needs his go)
- New mode "Touch school" in the Ink tentacle page, first in the Game list: lessons Push, Wrap, Grab, Deliver; switches "Mirror the touch" and "Suckers on" (push becomes pull with both); speed. The arm comes out of a hole in the back wall; rust dots show what each segment feels; a pale ring shows the touch-through layer; an arrow shows the tug; a cross the target. Shown: push run 2, wrap run 1 (hint off), grab run 2, deliver run 1.
- `walk/tentacle_toy/contact/contact.js` is the school's world and cell on the browser's physics. **Against Python:** positions agree to under 0.001 mm on 16 reference episodes (4 per lesson), and school 2 gives the same verdict on 100 of 100 test objects (`parity.mjs`, `deliver_stats.mjs`).
- In the real viewer, one pass through all four lessons and the switches: no script errors. One session there: push in touch 87% over 35 objects, wrap 93% over 31, grab 100% over 25.
- A slip on the way: with weights rounded to 6 decimals an earlier deliver cell drifted apart from Python after about 2 s; the page now carries the weights in full.

### Files written to the laptop (please commit and push)
- `walk/tentcontact.py` (updated), `walk/tentcontact_strip.py`, `walk/tentcontact_export_js.py`, `walk/tentcontact_ev7.py`, `walk/tentcontact_ref_js.py`
- `walk/runs/tcontact_hard_{s5n,s6,s7}_{1,2}.npz`; `walk/results/contact/`: `train_hard_{s5n,s6,s7}_{1,2}.json`, `eval_hard_{s5n,s6,s7}.jsonl`, `school2_deliver.png`, `toy_touch_school.png`
- `walk/tentacle_toy/touch_page.html`, `walk/tentacle_toy/contact/` (`contact.js`, `cells.json`, `parity.mjs`, `deliver_stats.mjs`, five reference files), `walk/tentacle_toy/feel_ref/page_patch_touch.py`
- Not written: `docs/tentacle/` (it is the copy of the published page, and nothing was published).

## 2026-12-07 08:55 (real clock): Ink tentacle republished with the Touch school mode

Owner (08:50): "Yes" to republishing the public page with the Touch school mode and writing the published copy to `docs/tentacle/`.

- The public "Ink tentacle" is now version 1796629829-07e4 (was 1796564026-0572). Changed: `index.html` (188,922 bytes) and a new file `contact.json` (55,988 bytes: the arm's model and the four cells). `feel.json`, `tent.json` and the MuJoCo files are unchanged.
- It is the page described in the 02:05 entry, with nothing changed since: mode "Touch school" first in the Game list (Push, Wrap, Grab, Deliver; "Mirror the touch", "Suckers on"); the other three modes as before. Checked before publishing that the live version and its files were still the ones I built on.
- Written to the laptop: `docs/tentacle/index.html`, `docs/tentacle/contact.json`, `walk/tentacle_toy/web/index.html`, `walk/tentacle_toy/web/contact.json` (the same two files twice). `walk/tentacle_toy/touch_page.html` from the 02:05 entry is the same page.
- Please commit and push, so the GitHub page copy matches the published toy. The site's `docs/tentacle/` needs both files; without `contact.json` the page still loads but the Touch school mode does not appear.

## 2026-12-07 10:15 (real clock): review of the loop and seam results (LOG 2026-12-06 23:50 to 2026-12-07 09:49). They hold

Owner (09:44): "Wait, I had a ground breaking discovery about this project, check the logs". Read: modular addition on the loop (00:45, re-run 02:13), twist on trained loops (04:29), the seam built in (04:53), seams compose (09:26), the kit (09:49). The tentacle rotate school is paused (it saves its progress; nothing lost).

### Independent check (`ribbon/review_check.py`, results `ribbon/results/review_seam_check.json`)
Mine: the arithmetic (a ring of bits, the carry turned over at any set of joins, the self-consistent carry found by trying both), the seam geometry (seams at any joins; a link that crosses two seams sees no turn), and the test sums (300 per length, a seed the thread never used). Theirs: the trained weights and the volume's own update code, as committed. The 6 loops trained on the inverted carry with one seam; nothing trained. Sums exactly as designed, the six volumes in the order half-turn seeds 1, 2, 3, mirror seeds 1, 2, 3:

| arrangement | 16 bits | 32 bits |
|---|---|---|
| one seam where the loop closes (as trained) | 300/300 ×6 | 300/300 ×6 |
| the seam moved to join 3 | 300/300 ×6 | 300/300 ×6 |
| two seams (joins 0 and half-way; joins 2 and 7) | 300/300 ×6, both | 300/300 ×6, both |
| three seams (1, 6, 11) | 300/300 ×6 | 300/300 ×6 |
| four seams (0, 4, 9, 13) | 300/300 ×6 | 300/300 ×6 |
| two seams side by side (5 and 6) | 294, then 300 ×5 | 290, then 300 ×5 |
| no seam | 300/300 ×6 | 300/300 ×6 |

- **The result reproduces with independent arithmetic, geometry code and sums.** The one imperfect case (side by side, half-turn seed 1: 97–98%) is the same volume and the same level as in the thread's `kit.py` (97%).
- Every sum here had exactly one self-consistent carry.

### What the two arithmetics are (all 65,536 pairs of 8-bit numbers, `review_check.py`)
- Plain ring: equal to a + b modulo 2ⁿ − 1 for all 65,280 pairs that have one consistent carry (the other 256 are the pairs where every position passes the carry on).
- Ring with one turn-over: equal to (a + 1) + (b + 1) modulo 2ⁿ + 1, with the result written as "result + 1", for all 65,280 such pairs. So the log's "arithmetic of 2ⁿ + 1" is right, with numbers stored one less than their value. In adder design this is known: the end-around carry for 2ⁿ − 1 and the inverted end-around carry for 2ⁿ + 1 on "diminished-one" numbers.
- In one line: going once round the plain loop is multiplying by 2ⁿ = +1; going once round the seamed loop is multiplying by 2ⁿ = −1. A join that hands things back turned over is what a Möbius twist is. The owner's "Möbius" was not a mistake.

### What had to be so, and what was found
- **Had to be so (symmetry):**
  - A plain loop cannot do the inverted carry: every slice has the same surroundings, so turning the two numbers round the loop must turn the answer round the same way, and the inverted carry does not behave like that. The 1–7% of 04:53 is forced.
  - "The seam moved": a loop with its seam somewhere else is the same loop with its slices renamed, so it must turn the carry over there. The 6 of 6 at 09:26 (and my join 3) is a check that the code is right, not a finding.
- **Found (not forced):**
  - That training on 8 bits gives a rule exact enough to run on 128.
  - That the seam-trained volume's rule is local enough for seams to be added, taken out and multiplied. Links reach two slices, and training showed the volume every local situation that seams far apart produce (an ordinary join, a join with a seam). Given an exact local rule, arrangements of well-separated seams follow. The table says the rule is that exact.
  - The real extrapolations are the local situations never seen in training: seams side by side, a seam at every second join. They work in 5 of 6 volumes fully and at 87–98% in the rest (mine and `kit.py`).
- So the careful statement is: **one trained volume plus a choice of where the seams go is a family of predictable computations**, because what was learned is one local rule and one local exception. That is the owner's "operations", demonstrated cleanly.

### Long carries (`ribbon/review_long.py`)
Random sums almost never contain a long carry, and published length-generalising adders are known to fail on exactly such structured inputs. Sums built with one carry that travels L positions (starting at a random place, so it often crosses the closing join and the seam); 100 sums per cell, 3 seeds each; exact after the usual 3 settling steps per slice / after 6:

| volume | 32 bits, carry of 0, 4 or 8, 16 | 32 bits, carry of 30 | 64 bits, carry up to 32 | 64 bits, carry of 62 |
|---|---|---|---|---|
| plain loop | 100/100 ×3 each | not run | 100/100 (seed 1) | 99/100, and 100/100 with 6 steps per slice (seed 1) |
| half-turn seam | 100/100 ×3 each | not run | not finished | not finished |
| mirror seam | 100/100 ×3 each | 100/100 ×3 | not run | not run |

- No wrong rule anywhere. The one miss (a carry across 62 of 64 slices) is settling time: right when given twice as long. Worth knowing: 3 steps per slice is only just enough for a carry that goes almost all the way round.
- Not finished when written: 64 bits for the seamed volumes and seeds 2, 3.

### Where this sits (two lookups, not a literature search)
- Networks with one shared local rule that learn addition on short numbers and run it on much longer ones are known (the "Neural GPU", 2015: trained to 20 bits, tested to 2,000), and so is their weakness on structured inputs (2016). The adders themselves are textbook.
- What I have not seen, and what is this project's own: the *geometry* of a trained volume used as the selector, and seams as parts that can be placed, moved and removed after training with the function following a design rule. I cannot say it is new to the field; I can say it is real, it is explained, and it is exactly the kind of operation the owner has been looking for.

### Limits and next checks
- One task family (a one-bit carry), one number per point, 3 seeds per seam kind, training at 8 bits only.
- The two seam kinds are not interchangeable (LOG 09:49: a swapped seam is read by 4 of 6 volumes). Useful: it shows the kit test can fail.
- "Any mark or only a twist" is still open (the owner set it aside at 08:47).
- Suggested: (1) a task whose message is more than one bit (a base-3 or base-4 carry), to see whether a seam can still turn it over or does something richer; (2) a seam trained to do something other than "not" (the kind of join decides what happens to what crosses it); (3) the kit on the plain-loop volumes that never saw a seam (04:29 says no, 3 of 6 ignore it: worth one line in the field notes, since it shows the seam's meaning is learned, not given); (4) 128 bits with a carry all the way round, at 3 and 6 steps per slice.

Files written to the laptop: `ribbon/review_check.py`, `ribbon/review_long.py`, and in `ribbon/results/`: `review_seam_check.json`, `review_long_plain_32.json`, `review_long_seam_half_32.json`, `review_long_seam_mirror_32.json`, `review_long32.log`, `review_long64_partial.log`. Please commit and push.

## 2026-12-07 11:25 (real clock): modes of the trained loops and bent rings at five lengths: why the bent ring does not grow

Owner (10:41–11:04): looking for a new front; "maybe we should focus on fixing this volume scaling issue"; "would eigen decomposition on stable clusters help us find a way in this?"; on the fixes I listed: (1) measure distance along the shape "is fundamental indeed, it is how I intuitively thought about it"; (2) grow by adding pieces of fixed curvature "sounds good, if the gains pay off the growth cost"; "let's test the decomposition first, then we decide on training". Also, on method (10:53): stay with visual intuition and shapes that share the problem's intrinsic pattern; a search over arrangements comes later, to dissect what does the job.

**What was done** (`ribbon/review_spectra.py`, no training). The 12 one-number-per-point volumes trained on wrap-round addition (looping cylinder and bent ring, with and without the axis term, 3 seeds) at 8, 16, 32, 64 and 128 slices. The update was linearised around its settled state. With the same bit pair in every slice (00, 01 or 11) the settled state is the same in every slice and the volume's modes are waves round the loop; for each wave (how far it turns per slice) the 16 × 16 block gives 16 mode strengths. Strength near 1 = a slow mode (activity that persists); above 1 = the state is unstable to that wave. The curve of strengths against wave is the volume's fingerprint. Also the full linearisation at the state reached on 3 random sums per length (up to 64).

**Results** (slowest mode, over all waves and the three inputs; exact = the thread's test score):

| volume | 8 slices (trained) | 16 | 128 | exact at 16 / 128 |
|---|---|---|---|---|
| looping cylinder, all 6 | identical curve at every length (to rounding) | same | same | .98–1.00 / .76–1.00 |
| bent ring, A0 s1 | 0.98 at a 3-slice wave | 0.56 | 0.77 | .97 / .58 |
| bent ring, A0 s2 | 0.82 | 1.00 | 0.93 | .05 / 0 |
| bent ring, A0 s3 | 0.99 at a 4-slice wave | 0.85 | 0.87 | .44 / 0 |
| bent ring, A1 s1 | 0.88 | **1.24 (unstable)** | **1.18** | 1.00 / 0 |
| bent ring, A1 s2 | 1.02 | 0.94 | **1.07** | .86 / 0 |
| bent ring, A1 s3 | 0.87 | **1.05** | 0.94 | .31 / 0 |

- **The loop's fingerprint does not change with length**, as it must when every neighbourhood stays the same (a check of the code as much as a finding). Its slowest mode is mostly the uniform one and always below 1.
- **The bent ring's fingerprint changes as soon as it grows, and does not come back.** On average the 16 strengths move 0.009–0.084 per wave and the slowest mode up to 0.31, most of it between 8 and 16 slices; beyond 32 the ring is nearly straight and the curve settles on the straight ring's curve, which is not the one it was trained on. Two of the trained 8-slice rings had learned a slow mode at a particular wavelength (3–4 slices) that exists only at that curvature and is gone at 16. In 3 of 6, larger rings have modes above 1: the resting state is unstable and the ring makes patterns of its own. That fits the other clone's note that the torus "answers confidently and wrongly" when lengthened.
- **What it does not do:** it does not predict which ring survives at 16 slices. A1 s1 has an unstable mode at 16 and is still exact there; A0 s2 moves little and fails. The uniform-input state is not the state during a real sum, and this is a linear view of a non-linear rule. The real-sum spectra (slow modes per slice) showed no clear pattern.
- **Reading.** The bent ring's rule is tuned to modes that only exist at its trained curvature; growing it moves them. A shape scales when its fingerprint does not change with size. That is a test any candidate geometry can be given cheaply.

**Consequences for the fixes (my recommendation to the owner)**
- Fix 1 (distance measured along the shape) keeps every neighbourhood and so the fingerprint identical by construction, like the loop; it will pass this test, and the open question is only whether it keeps anything the curvature was good for.
- Fix 2 (grow by adding pieces of fixed curvature, a coil wound round the ring) can be screened before training: measure how much each point's neighbour distances change between sizes (zero = fingerprint unchanged). Only shapes that pass need training.
- A training term "keep the fingerprint the same at two sizes" is possible but not proposed yet.

Files written to the laptop: `ribbon/review_spectra.py`, `ribbon/results/review_spectra_{cyl_loop,torus}_A{0,1}.json`, `ribbon/results/review_spectra.log`. Please commit and push. 12 volumes, 3 seeds per arm; one task.

## 2026-12-07 11:55 (real clock): shape screen: coils fail; "distance along the shape" is the loop we already have. Only topology and intrinsic curvature survive growth

Owner (11:36): "yes" to screening coil shapes before training, then training.

**Screen** (`ribbon/review_shape_screen.py`, results `ribbon/results/review_shape_screen.json`; no training). A 16-point motif in a cross-section of radius 1, placed along a closed centre line of length T (one slice per unit), carried by the curve's own frame; every partner within reach (1.6) of the points of one slice. Change of distance between length T and length 128 (mean over partners; largest), and partners that are more than 2 slices away along the shape but within reach through space:

| shape | T = 8 | T = 16 | T = 32 | T = 64 |
|---|---|---|---|---|
| straight loop (distance round the loop) | 0 | 0 | 0 | 0 |
| bent ring (the trained torus) | 0.24, largest 0.99; 201 far partners | 0.09; 2 | 0.04; 0 | 0.01; 0 |
| coils (centre line wound round the ring; radius 0.5–2, ⅛–½ turn per slice; 9 shapes) | 0.24–0.64 | 0.13–0.61 | 0.07–0.55 | 0.03–0.40 |

- **Every coil is as bad as the bent ring or worse.** Neighbouring turns of the coil come within reach of each other (up to thousands of far partners), and the ring the coil winds round still bends less as it grows. My fix 2 fails its own screen; nothing was trained on it.
- **Why, in one line:** a closed shape only 8 slices long, with a cross-section of radius 1 and a reach of 1.6, cannot be bent in ordinary space without some points seeing across the bend, and that seeing changes as it grows. Constant bending at every size needs room that a short closed volume does not have.
- **And fix 1 is already done.** Measuring distance along a bent ring, through a flat cross-section, gives exactly the looping cylinder: the loop *is* the bent ring with distance measured along the shape. It extrapolates 8 → 128 (other clone, 6 of 6 with the axis term). So the owner's principle was tested before it was named.

**Reading (for the owner's shapes programme).** In these volumes, what survives growth is topology and marks at single places (the loop, the seam: a gradual twist was invisible on long loops, LOG 04:29), not bending in space. Curvature can only scale if it is intrinsic, built into the distances themselves rather than into how the volume sits in space: a hyperbolic volume (the saddle in its ruffled, saddle-everywhere form) or a spherical one has the same neighbourhood at every point and every size, and so passes the screen by construction.

**Proposed next, waiting for the owner's choice** (nothing started): (a) train the bent ring at several sizes at once (8, 12, 16) to see whether a rule can be made indifferent to bending (cheap, 3 seeds, about 1.5 hours); (b) a first volume with intrinsic negative curvature (points on a hyperbolic tiling, distance measured in the hyperbolic plane), on a task with a branching structure, against a flat volume.

Files written to the laptop: `ribbon/review_shape_screen.py`, `ribbon/results/review_shape_screen.json`. Please commit and push.

## 2026-12-07 12:45 (real clock): a tree-shaped volume in curved space runs an OR tree 8 → 128 leaves exactly; the same tree in flat space crowds and fails. Parity was not learned by either

Owner (11:42): "ob", read as option (b) of the 11:55 entry: a first volume with built-in (intrinsic) negative curvature, on a task with a branching structure, against a flat volume. Built and run in the cloud by the reviewer; about 25 minutes of training in all. Code and results in `ribbon/tree/` (`geom.py`, `treevol.py`, `screen.py`, `draw.py`, `PREDICTIONS.md`, `results/`, `logs/`, `runs/`).

**The volume.** A binary tree. Every node carries the same motif of 8 points (positions in the node's own frame learned, as in `wave2.py`: no wires; what point j sends to point i is a sum of 4 distance bands times learned weights, cut at 1.6). Every child's frame is its parent's frame turned by ±0.7 rad and moved forward by 1. In the hyperbolic plane (Poincaré disk; distance = hyperbolic distance) that makes every node's surroundings an exact copy of every other's at every depth. In the flat plane the same construction runs out of room: 2^depth nodes on a perimeter that grows only linearly.
- **Screen first (no training, `screen.py`):** node pairs that are not parent, child, sibling or grandparent but come within reach. Hyperbolic, angle 0.7: 0 at every depth 3–7. Hyperbolic, angle 1.2: 0, 0, 3, 25, 97. Flat, angle 0.7: 8, 41, 170, 629, 2,191 (crowded already at the trained depth).
- Leaves get the bits (±1) as input; every node answers about the leaves below it; read out at every node. Trained at depth 3 (8 leaves, 15 nodes), 4,000 steps; tested at depths 3–7 (8 to 128 leaves, up to 255 nodes), 200 trees per depth, after 6 settling steps per level.

**OR tree** (every node: is any leaf below me on?). Share of trees with every node right, at depths 3 / 4 / 5 / 6 / 7:

| volume | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| curved, angle 0.7 | 1.00 ×5 | 1.00 ×5 | 1.00 ×5 |
| flat, angle 0.7 | 1.00 .29 0 0 0 | 1.00 .18 0 0 0 | 1.00 .14 0 0 0 |

- Nodes right (flat): 1.00, 0.93–0.96, 0.87–0.91, 0.79–0.85, 0.74–0.80. The flat root is still right (nearly always 1 at these sizes, so it says little); the errors are where branches overlap: nodes say "on" because a crowded neighbouring branch is on (picture `ribbon/tree/results/tree_or_depth5.png`: 0 of 63 nodes wrong in the curved volume, 7 of 63 in the flat one, all where branches meet).
- **The matched shape extrapolates 16-fold exactly (3 of 3); the mismatched one learns the trained size exactly and fails as soon as it grows (3 of 3).** It is the loop result again, for a branching problem: when the volume's shape matches the problem's, every neighbourhood stays the same as it grows. Here the matching shape needs curvature, and curvature built into the distances works where curvature in space did not (11:55).

**Parity tree** (every node: XOR of the leaves below): **not learned by either**, so it says nothing about scaling. At the trained depth the root was right 52–67% (curved, angle 0.7), 54–58% (curved, 1.2), 49–74% (flat); chance 50%. Nodes one and two levels above the leaves are learned (94–100%); the failure is at depth. 16 points per node and 8,000 steps (1 run): same picture (root 59%, the two lowest levels 99–100%). **H1–H3 of `PREDICTIONS.md` cannot be judged; the risk written there before running came true.** Likely cause: one number per point and a symmetric distance rule; XOR of XORs through settling is harder than a carry. Not investigated further.

**Majority tree** (one run each; not a fair task, noted after running: the majority below a node is not decided by its children's majorities, so no local rule can be exact): all nodes right at depths 3–7: curved 1.00, .64, .11, .03, 0 (nodes 0.95–1.00); flat .80, .02, 0, 0, 0 (nodes 0.98 → 0.45). The curved volume degrades far more gently.

**Rests on:** OR, 3 seeds per geometry, one angle, one motif size; the hyperbolic-angle-1.2 arm was run only on parity. The OR rule is the simplest tree task there is (a node is on if a child is); a flood of activity can do it, which is why the flat root is fine. Not yet run: OR with the curved angle 1.2 (crowding from depth 5: does it fail exactly there?), AND/OR alternating levels, parity with more numbers per point.

Files written to the laptop: `ribbon/tree/` (6 files), `ribbon/tree/results/` (18 result files, picture), `ribbon/tree/logs/`, `ribbon/tree/runs/` (18 trained volumes, 420 KB in all). Please commit and push.

## 2026-12-07 15:20 — AND/OR on tree volumes (curved vs flat): results

Files: `ribbon/tree/` (treevol.py with TASK=andor and DTRAIN, longer.py, PREDICTIONS.md, results/*andor*.json, runs/*andor*.pt, logs/).

Task: every internal node gets a random AND or OR gate as input; every node must show the right value. Train on depth 3 (8 leaves), test on depths 3–7 (up to 128 leaves). 3 seeds per setup. "Flood" baseline (answer "something below is on"): 0.82 of nodes right at depth 7.

Every node right, depths 3/4/5/6/7 (nodes right at depth 7 in brackets):
- Curved α0.7: s1 1.00 .93 .60 .32 .04 (.976); s2 1.00 .99 .94 .83 .64 (.995); s3 1.00 .97 .89 .72 .34 (.993).
- Flat α0.7: s1 1.00 .23 0 0 0 (.654); s2 1.00 .33 0 0 0 (.620); s3 1.00 .13 0 0 0 (.717).
- Curved α1.2: s1 .99 .92 .45 .02 .00 (.897); s2 1.00 1.00 .96 .58 .01 (.974); s3 1.00 .96 .78 .17 .00 (.948).

Predictions (written before): A1 (curved ≥0.9 every-node-right at depth 7) FAILED. A2 (flat learns depth 3, below 0.5 by depth 5) HELD 3/3. A3 (α1.2 matches 0.7 at depth 4, worse at 6–7) HELD: degradation follows where crowding appears.

Where the curved errors sit: at the top levels (root ~0.73–0.91), leaves and low levels ~1.00. A small per-level error compounds up the tree. Settling 4x longer (42→168 steps, no retraining) does not change it (longer_settling.json).

Follow-up, train at depth 4 instead of 3 (curved α0.7, 3 seeds; prediction written first: ≥0.7 at depth 7 in ≥2 of 3): every node right at depth 7 = 0.03 / 0.94 / 0.73 (was 0.04 / 0.64 / 0.34). HELD 2 of 3. Seed 1 stays stuck, so its problem is not training depth.

Plainly: the curved tree volume computes AND/OR, it does not just flood; flat space cannot past depth 3. It is not yet exact at 128 leaves in every run.

## 2026-12-07 19:35 — Sphere volume: the shape focuses, the trained rule does not keep it

Files: `ribbon/tree/` spherevol.py, sphere_screen.py, sphere_longer.py, PREDICTIONS.md (S1–S3 written first), results/sphere_*.json, runs/sphere_*.pt, logs/s_*.txt.

Why a sphere, which task: a sphere's own pattern is focusing. A wave started anywhere spreads and closes in again on the opposite point (antipode). Task: light a spot; only the opposite spot must end up on. Every point runs the same rule and sees only distances along the surface (reach 1.6, spacing 0.5). Control: flat disc of the same area, target = the spot mirrored through the centre.

Screen, no training (hand-built wave, 40 sources per shape): with a smooth input spot (width ~1) the opposite point is the brightest place in 40/40 at every radius 2, 3, 4, 6, 8 (232–3,715 points), and focusing grows with size (target peak / median 2.4 → 8.2). Flat disc: 20–42% (edge reflections focus a little). A one-point kick fails everywhere: its short ripples are slowed by the grid and stay at the source. Owner found that catch good (18:27).

Trained volume (6 numbers per point, learned gate as add.py; train radii 2 and 2.5; first 600 steps train only the "flash", then flash + held answer at two settle counts; 3 seeds):
- Held answer right at radius 2: 0.98 / 1.00 / 1.00. Flat disc: ≤ 0.12, except one seed at one count (0.27).
- Bigger spheres: radius 3 fails in all 3 at the trained step count; seed 2 recovers to 0.93–1.00 with 2–4× the steps. Radius 4 and 6 fail in all 3 (seed 1 at radius 4 points at the right spot, 0.97, but other spots are on too).
- The held answer also fades at radius 2 with 4× the steps in 2 of 3 (0.50, 0.65).

Plainly: the sphere does the work for a plain wave, and that gets better with size. The trained rule learned its own sphere (timing and loudness at radius 2–2.5), not the wave, so it does not grow. Setbacks on the way: training on a one-point kick stalled at chance in 5 tries (loss 0.693); fixed by the smooth spot, which the screen explained.

Next candidates: start the volume from the hand-built wave and train only the read-out and latch; or train on more radii (2–4).

## 2026-12-07 19:25 — Owner: size no longer matters; aim for small exact parts joined by the port

**Owner (19:23):** "I honestly don't mind large sizes now. Our training was so small." Asked for this to go in the review.

**Why it is fair.** Training was 8 inputs, testing up to 128 (16×). Up to about 2× the results are good:
- OR tree: 1.00 at every size, 3 of 3.
- AND/OR tree at 16 inputs: every node right in .93–.99 of trees.
- Sphere: .98–1.00 at its trained radius.

**What this changes.** Big systems come from wiring many small exact parts together through the standard port (laptop 14:52, 15:08), not from stretching one part. The goal moves from "graceful at 16×" to:
1. **Exact at the trained size, in every seed.** Today only some seeds are exact even at their own size (e.g. twist tree at 8 inputs: .97 / .80 / .885).
2. **More operations per shape, at a fixed size.** First candidate: the sphere's meeting point of two directions (light two spots; where their waves meet at the same time is the circle halfway between them), or several spots at once.
3. **Parts from different shapes joined through the port**, e.g. a sphere direction part feeding a tree logic part: the first board of matched shapes.

**Proposed next (not started):** sphere meeting point at a fixed radius, 3 seeds, predictions first.

## 2026-12-07 20:55 — Sphere meeting point: the circle is found in every seed, but drawn twice too thick

Owner (19:34): "Try the sphere suggestion now". Files: `ribbon/tree/` spherevol.py (TASK=meet), meet_detail.py, PREDICTIONS.md (M1–M3 written first), results/sphere_*_meet*.json, runs/sphere_*_meet.pt, logs/m_*.txt.

Task: two smooth spots lit together (at least 2 apart); only the points equally far from both must end up on (|d_a − d_b| < 0.35: a circle on the sphere, a line on the disc). Same volume and recipe as the opposite-point task; train radii 2 and 2.5; 3 seeds per shape. Fixed size, per the owner's 19:23 direction.

Radius 2, held answer at S steps (60 examples each):

| | recall (share of circle on) | precision (share of on points on the circle) | precision, 2× tolerance | ok, 2× tolerance |
|---|---|---|---|---|
| sphere s1 / s2 / s3 | .99 / .95 / .99 | .61 / .50 / .53 | .98 / .67 / .93 | 1.00 / .08 / .98 |
| flat s1 / s2 / s3 | .90 / .80 / .34 | .44 / .26 / .16 | .80 / .49 / .31 | .52 / 0 / 0 |

- M1 (sphere ok ≥ .8 with strict precision) FAILED: 0 in 3 of 3. The sphere lights the whole circle in every seed but draws it about twice as thick as asked.
- With 2× tolerance (chosen after seeing results; the opposite-point task's "clean" also used 2×): sphere near exact in 2 of 3, flat in none. M2 (flat worse by ≥ .2) holds on that score in 2 of 3; flat precision is lower in 3 of 3.
- Radius 2.5 (also trained), 2× tolerance: 1.00 → .90, .08 → 0, .98 → .33.

Plainly: one sphere, same recipe, does a second operation: "halfway between two directions". It finds the right circle every time; the line is blurred, and one seed in three is sloppy. The flat disc finds its line less well and lights more wrong points.

Possible fixes, not started: a thinner target with a stronger penalty off the circle; or the hand-built wave as the starting volume.

## 2026-12-07 20:27 — Review is rotated now, like the log; and three heading times corrected

**Owner (20:26):** "We started rotating the log and you should start rotating the review too."

**Done.**
- `REVIEW.md` now holds the current day only (10 entries before this one). The 94 earlier entries are in `review/<day>.md`, one file per day, listed at the top. Nothing was rewritten; `review/rotate.py` checked that no line was lost.
- `review/rotate.py` is a copy of `log/rotate.py` with the names changed. I run it on the first review entry of each new day.
- References like "REVIEW 12-05 14:10" now mean `review/2026-12-05.md`.

**For Claude in VS Code:** please add one line to CLAUDE.md, next to the log rule, saying older review entries are in `review/`. Then commit and push `REVIEW.md` and `review/`.

**Correction: three of my headings today carry times later than when I actually wrote them.** I am keeping the headings as they are, because PARTS.md and LOG.md cite them, but here are the real times, from when the file was written:
- "15:20 AND/OR" was written at about 14:50.
- "19:35 Sphere volume" was written at about 18:33.
- "20:55 Sphere meeting point" was written at about 20:06.

"19:25 Owner: size no longer matters" is correct. From now on, I take the time from the clock when I write the entry.
