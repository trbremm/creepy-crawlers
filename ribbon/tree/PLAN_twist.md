# Plan for the next session: the twist tree (OR + NOT by shape) and what follows

**Status 2026-12-08:**
- Section 3 (mirror-paired motif) is **done**: 5 of 9 seeds are exact at 8 inputs, and a check at step 1,000 removes the failing family (LOG 12-08 05:45; log/2026-12-07 21:57).
- Section 4's open threads are carried in `ROADMAP.md` (line 1).

Written 2026-12-07 21:20 by the VS Code session that ran this thread (owner: "write a plan, I will retire you for a new session").
Read it with `LOG.md` (today's entries 17:29–21:16 hold every number), `PARTS.md` (the parts list) and `CLAUDE.md` (working agreement).

## 1. Where the project stands (the owner's goal)

- **The goal:** design a brain on purpose, like a circuit board, "by any means; it's the intentionality". Parts with a known job, joined
  at standard interfaces (memory: `brain-like-circuit-board`).
- **The bar since 19:23** (owner: "I honestly don't mind large sizes now"): a part counts when it is **exact at its trained size in every
  seed**. Growing to 16× is a bonus. Big systems come from joining small exact parts through standard ports.
- **What is ready:**
  - adder and subtractor chains joined through the **labelled port** (random boards exact to 64 bits);
  - seamed loops;
  - the reviewer's plain OR tree;
  - the AND/OR tree with gate labels (every node right at 8 inputs, 3/3);
  - the sphere's opposite point (radius 2).

  See `PARTS.md`.

## 2. The twist tree so far (all in `ribbon/tree/`, curved α .7, 3 seeds per arm)

**The idea (owner): "a NOT ... just a twisted cylinder".**
- A twisted branch is the child's whole subtree mirrored in its own frame (z → conj z), which gives a NOT on that edge.
- Every node is OR, with no gate label, so the circuit is pure shape.
- Code: `twisttree.py`. Env switches:
  - `PHASE` (phase code);
  - `BAL` (balanced training trees);
  - `K` (points per node);
  - `DIR` (direction from the drum mode);
  - `UNIQ` (worst-start term);
  - `STEPS`.

**Every node right at 8 inputs** (the bar is ≥ .95 in all 3 seeds):

| Arm | s1 | s2 | s3 | LOG |
|---|---|---|---|---|
| plain recipe, 4k steps | .97 | .80 | .885 | 17:56 |
| 12k steps | .98 | .82 | .93 | 18:33 |
| balanced trees | .80 | .795 | .945 | 19:08 |
| phase code | .84 | .875 | .90 | 19:53 |
| phase, K 12 | .845 | .86 | .62 | 20:27 |
| phase + direction (g .25) | .74 | .905 | .925 | 21:16 |
| **phase + direction + worst start** | **.99** | .86 | .84 | 21:16 |

**What we learned:**
1. **The twist is read in every volume.** With the twists hidden: .085.
2. **Errors sit at the top**, mostly at the root's "off" answer when both of its inputs are off. Its readout margin for "off" fades with height (19:08).
3. **Hand-built at the level of links** (`handtree.py`, 20:32): one shared rule with symmetric links and twists as sign flips is **exact at 8 inputs**. So the shape can do it, and training is what falls short. With symmetric links, larger trees lock into wrong resting states (.28–.64 at 128 inputs).
4. **Direction from the shape** (`handtree_eig.py`, 20:36): the owner's eigen idea.
   - The plain leading eigenvector peaks below the root. That fails.
   - The **drum mode** (link Laplacian, leaves clamped) rises from every child to its parent. With downhill links at ×.75, the hand tree is exact to 128 inputs.
   - In the point volume, the drum mode also rises on every link. But g = .25 did not help the trained volumes.
5. **The trained volumes remember their start** (21:16). Started in the wrong phase, the volumes trained without the worst-start term reach a fully right tree in 0–1% of cases; about 20% of their nodes hold the start. The worst-start term (`UNIQ=1`) removes most of that. B s1 is the best twist tree yet: .99 at 8 inputs, .94 at 16, .36 at 128, and the same from the worst start.

**My reading of why it stays fuzzy (not yet tested).**
- The ribbon's seam was a clean NOT: a half turn of a ring lands every point exactly on another point's position, so it only swaps which point plays which role.
- Mirroring a freely learned 8-point motif does **not** land points on points. It makes new, slightly different distances, so how well the twist is read depends on fine point positions. That would explain the big differences between seeds.

## 3. Next experiment (agreed in direction by the owner; not started): mirror-paired motif

**Change.** Make each node's motif mirror-paired, so that a twist is an exact swap of roles. This is dual rail built into the shape, as in the hand build.
- K = 2M points: M learned positions z_m, plus their mirror images conj(z_m), in the node's frame. The real axis is the branch line to the parent.
- Every point keeps its own bias, input gain, answer weight, free gain, and phase-pattern entry.
- A twisted node conjugates its motif: conj([z, conj z]) = [conj z, z]. Each point lands exactly on its partner's spot. So the "true" and "false" roles trade places, which is a NOT, and the geometry is identical.
- **Geometry check (done on paper, 2026-12-07):** with children at ±α, an untwisted right child's rails appear swapped relative to the left child, as seen from a mirror-symmetric parent. That is a fixed convention, not a problem. The parent can use two input pairs, (T-left, F-right) and (F-left, T-right), and an output pair (T-out with an OR threshold, F-out with an AND threshold). These all respect the mirror pairing, so the job fits.

**How to build it.**
- In `twisttree.py`, add an env `PAIR=1`.
- After `net = TV.Vol(SEED)` (and `add_phase`), replace `net.local` by a function that uses only the first M = K/2 of `net.rho`/`net.phi`: compute z, then return `torch.cat([z, z.conj()])`.
- Keep K = 8 (M = 4), so the number of points is unchanged.
- Points with φ = 0 are their own partner; that is fine.
- Add `_pair` to the run name.

**Arms** (3 seeds each, 4,000 steps, `GEO=hyp`):
- C: `PAIR=1 PHASE=1 UNIQ=1`
- D: `PAIR=1 PHASE=1 UNIQ=1 DIR=0.25`

**Compare** with B (phase + direction + worst start: .99 / .86 / .84).

**Predictions to log before running:**
- C or D: every node right at 8 inputs ≥ .95 in ≥ 2 of 3, and the spread between seeds ≤ .05 (B's spread: .15).
- Worst start within .03 of the plain score.

**If it fails:**
- the tree of tubes (each branch a short ring cylinder like the ribbon, with the twist as a half-turn seam we know works);
- or B for longer (12k steps) and with g = .5.

**Practical:**
- A run takes about 16–21 minutes with 6 in parallel. The depth-7 scoring is the slow part.
- `evaluate` prints the worst-start score when PHASE is on.
- Inline analyses used today (root error by input case, margins by height) are written out in the LOG entries 18:33–20:27. Copy them from there.

## 4. Other open threads (for the owner to pick from; none started)

- **Live learning without backprop** (owner asked, 20:40): the hand tree is a symmetric energy network, so a local rule (settle, nudge the answer, settle again, change each link by comparing its two ends) could learn while running. The weakened downhill links would carry the nudge. Its own experiment.
- **Geometric hand build** of the twist tree (option (a), 20:32): realize the hand-built links with point positions and the 4 band weights. Then train from there, as the reviewer suggested for the sphere.
- **First real boards** (`PARTS.md`, bottom):
  - the tentacle (touch school → standard port → bend cell; owner asked whether the tentacle mini-schools can be joined with our operations: yes, at the join, LOG 19:53);
  - sphere "halfway circle" → converter → tree leaf.
- **The drum-mode direction for other shapes** (sphere: lit spots as the clamped inputs; tentacle: the skin).

## 5. Working rules that matter here (details in CLAUDE.md and memory)

- **Log stamps:** run `date` in a separate call before writing any LOG entry; the clock is the stamp.
- **First entry of a new day:** run `python log/rotate.py`. Older entries are in `log/`, older review entries in `review/`.
- **Before running:** write the predictions in LOG.md. Use 3 seeds. Never overwrite result files; suffixes come from the env switches.
- **Shared main branch:**
  - fetch and merge before pushing; never force-push, rebase or amend;
  - stage only your own files by name; commit the reviewer's files as left when they ask;
  - leave other sessions' untracked files alone (`arith/runs`, `ca/runs`, `sprite/`, `walk/...`).
- **Commit trailer:** `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **The owner wants plain explanations and honest failures,** with numbers and the number of seeds behind them. They often bring ideas (twist = NOT, moiré/phase, eigen direction). Take them seriously, test them with controls, and say plainly what held.
