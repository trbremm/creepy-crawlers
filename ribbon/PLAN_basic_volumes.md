# Plan: the next basic volumes (clock, memory bit, router, position memory, delay line)

Written 2026-12-08 05:34 by the VS Code session (owner: "What other basic volumes should we do next?" → "Save the plan"). Nothing here is started.
Read with `PARTS.md` (the parts list), `ribbon/tree/PLAN_twist.md` (the twist tree) and `CLAUDE.md` (working agreement).

## Why these

- **The goal** is a brain designed like a circuit board: parts with a known job, joined at standard ports (`PARTS.md`).
- **What the method is good at.** A volume does well when its shape matches the problem and every neighbourhood stays the same as it grows:
  - the loop and its seam for carries;
  - the curved (hyperbolic) tree for branching logic;
  - the sphere for focusing.

  Shapes bent in ordinary space do not scale (REVIEW 12-07 11:25 and 11:55). Game of Life is not a target any more (owner, 2026-12-08): a flat-grid rule gains nothing from shape.
- **What the board is missing.** We have arithmetic (adder and subtractor chains, seamed loops) and logic (OR and AND/OR trees; the twist tree is close). We have no **timing**, no **one-bit memory with write control**, no **routing**, and no memory of **position**.
- **The bar** (owner, 12-07 19:23): exact at the trained size in every seed. Growing is a bonus. 3 seeds per arm, with predictions in LOG.md before running.
- **The requirement learned on 12-07:** a part that joins others must follow its current input, with one resting state per input. Two threads found this independently: the composition thread's latching and `track` training (branch `claude/project-thread-pr6u79`), and the twist tree's worst-start term (`UNIQ`). Every part below that is meant to follow its input should pass a late-input or worst-start test. The memory bit is the deliberate exception: latching is its job, and its write input is how it lets go.

## 1 + 2. One ring, two jobs: memory bit (even number of seams) and clock (odd number)

**Idea.** A loop whose joins pass a one-bit signal on, with each seam turning it over (the operation already shown in `twistadd.py` / `kit.py`).
- Going once round multiplies the signal by (−1)^(number of seams).
- **Even:** two consistent resting states (all "on" or all "off" up to the seams). The loop is a **memory bit**.
- **Odd:** no consistent resting state except silence. The signal has to keep turning over as it goes round. The loop is a **clock**, a ring oscillator (in electronics: an odd number of inverters in a ring).
- So one trained rule plus a choice of seam count gives either part. **Adding a seam turns a memory into a clock.** That is an operation in the owner's sense.

**Build** (`ribbon/`, on `wave2.Vol` as `twistadd.py` / `loopmem.py`; no wiring, links from point distances):
- The task is to pass the bit to the next slice with a delay of a few steps, and to hold it when nothing new comes in.
- The read-out is at every slice.
- A write input at one slice, with a strength and a duration, forces the bit there.
- **Train** with 0 and 1 seams together, so the rule learns "pass on" and "pass on turned over". The kit result (12-07 09:49) says a rule trained with one seam reads seams anywhere.
- **Test with no retraining:**
  - 0, 1, 2 and 3 seams, at several positions;
  - loop lengths 8, 16, 32.

**Questions and first predictions to sharpen before running:**
- **Memory (even seams):** after a write, the bit holds for 10× the trained wait in every seed, and a second write flips it. There are exactly two resting states: from random starts it ends in one of the two, never in a mixed pattern.
- **Clock (odd seams):** the read-out at one slice alternates with a steady period. The period is proportional to the loop length (about 2 × length × the steps per slice), and it is the same in every seed to within 10%.
- **Risk:** the odd ring settles to silence (all near 0) instead of oscillating. If so, train the oscillating case directly (target: the alternating read-out), or keep the gain high enough that silence is unstable. Check the linear modes as in `review_spectra.py`.
- **Already known:** loop memory of smooth analog patterns holds .95 at 8× the trained wait (`loopmem.py`, log/2026-12-07 10:10, 3 seeds). That suggests the digital bit will be easy; the new parts are write control and the clock.
- **Also check:** `cog/` (the reviewer's cognition schools) has a "clock speeds" school. Read it before building, so nothing is duplicated.

**What the board gains:** a clock for timing and for the crawlers' gait rhythm, and a set/reset memory bit.

## 3. The curved tree run downward: decoder / router

**Baseline, 12-11.** On the existing geometry, a receiver picked the nearest
output socket in the preceding phase. The curved tree was exact from 8 to
128 leaves in all three jitter seeds, including every live address change.
At 128 leaves the flat tree got 22–27 addresses right per seed.
[Results](tree/results/router_probe_20261211.json) ·
[Replay](../docs/volume/router.html).

**School, 12-11.** A shared gate and distance filter trained at eight
leaves carried every fresh address and tested live change to 128 leaves
at ½×–3× emitter density, in three curved seeds. The flat arm failed.
Mixed-reach training preserved exact routing at 75% socket reach. The
frozen mixed-reach models passed without phase labels at 1× and 3×
on three new placements per model. The shorter phase-free curriculum
missed the three-seed bar.
[School results](tree/results/router_school_20261211.json) ·
[Mixed reach](tree/results/router_mixed_reach_20261211.json) ·
[Phase ablation](tree/results/router_phase_20261211.json).

**Directional sockets, 12-11.** An oriented pair of points supplied
the emission direction through a shared local angle rule. At half
reach and without phase labels, 25° and 40° half-angles were exact
through 128 leaves across three frozen models, three new placements
and four emitter densities. The radial control failed at 128 leaves.
[Matched results](tree/results/router_direction_20261211.json).

**Unpaired field receivers, 12-12.** At half reach, the same three frozen
models used a local emitter axis and a 25° aperture to route through
independently jittered receiver clouds at ½×–3× density. The unpaired and
paired arms passed every tree route, live change and withdrawal through
128 leaves. Both passed the same-phase rival check through 32 leaves.
At 128 leaves, jitter moved one rival inside both cones at ½×, causing
one failure per checkpoint. The next test is angular clearance between
intended and rival receivers under jitter.
[Run and controls](../log/2026-12-12/0007-unpaired-directional-routing-meets-the-tree-bar.md).

**Idea.**
- The same hyperbolic tree as `treevol.py`, but the signal enters at the root and travels toward the leaves.
- Each internal node gets an address bit (first version: given as an input label per node, as the AND/OR tree's gate labels were).
- A node passes its signal to its left child if its bit is 0, to its right child if 1. Exactly one leaf lights for each address.
- The OR/twist tree gathers; this one distributes. Together they are the two halves of a tree "bus".

**Build:** `ribbon/tree/`, reusing `treevol.py` / `twisttree.py` geometry, phase code and worst-start term. Train at 8 leaves; test 8 → 128.

**Predictions to sharpen:**
- Every address lights exactly its leaf, at 8 leaves, in every seed.
- Curved is better than flat (as for OR).

**Open design question:** can the twist do the selection, with the address given by shape instead of input? Probably not for a live address, because the shape is fixed. Keep the address as input.

## 4. Flat torus: position memory (later; a bigger build)

**Idea.**
- Points on a torus whose distances wrap round in both directions (flat in itself, not bent in space, so it passes the shape screen of REVIEW 12-07 11:55).
- A bump of activity sits somewhere and stays (memory of a position).
- A velocity input moves it (path integration). It is position memory for navigation (memory: `navigation-organic-not-optimal`, `working-memory-fundamental`).

**Questions:**
- Does the bump hold its place, and does it move by the right amount per unit of velocity, in every seed?
- Does a torus trained at 8 × 8 work at 32 × 32?
- Moving a bump needs a direction, so the rule needs a signed axis term (as `wave2.py` AXIS) or a shape-made direction.

## 5. Delay line (lowest priority)

- An open cylinder where a bit pattern moves one slice per step: it holds a pattern for a set time (the "delay layer" the owner suggested on the composition thread).
- **Already known:** travelling round the loop was learned in 5 of 9 runs and only for the trained waves (`loopmem.py` MODE=travel, log/2026-12-07 10:10). The adder chain already carries a bit along slices.
- Do this only if a board needs it.

## Order and cost

1. **Ring (1 + 2):** reuses the ribbon code. About 6 runs (3 seeds × 2 arms), each tens of minutes on the CPU.
2. **Tree router (3):** reuses `twisttree.py`. About 30 minutes for 6 runs.
3. **Torus (4):** a new geometry and task.
4. **Delay line (5):** only if needed.

**After each part:** write a datasheet line in `PARTS.md`, render a scene for the volume viewer (memory: `render-volumes-to-see`), and try one join through the standard port, with the late-input test.
