## 2026-12-13 14:09 — Are same-answer state averages safe at matched displacement

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L09 (you changed agent_shelf/emergence/school.py) Exact-rule controls inside the board show which skill is missing before any school is run (exact leak 17.2 vs exact delay 13.7 food). **Do:** put the ideal version of each candidat
  reflex L10 (you changed agent_shelf/emergence/school.py) When an experiment surprises you, the next job is often already on the shelf or is a smaller operation another creature needs. **Do:** run `python lookup.py` on the operation, not
  reflex L19 (you changed agent_shelf/emergence/school.py) The seed picks the solution: 3 of 9 twist-tree seeds fall into one failing family visible by step 1,000. **Do:** screen seeds early and report failures by family. ([SCHOOLS 9])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

L63. Even histories survived replacement by their mean better than odd
histories. Same answer does not imply a convex set of states. On six
frozen staged models only, move 25%, 50%, 75%, 100% to the parity mean.
Compare equally long random displacements per history and continuation,
unclipped as in the earlier noise probe. Predict odd histories suffer
more toward the centre than even, but random directions may be worse.
Use 256 new shared 29-cue suffixes per seed. Draw a bilinear sheet through
the four states per group using the first 128 suffixes. The centre is the
mean. A low patch inside a group would refute safe interpolation. No tuning.
Inspecting the 25x25 map picked the midpoint between 001 and 010 on
seeds 442 and 446. It failed 128/128 while both endpoints passed. Verify
this selected contrast on 4096 new suffixes per seed. Report all six
seeds and the immediate sign, then stop. Expect both selected midpoints
to remain below 5% despite both endpoints remaining above 95%.

At 75% of the way to the odd centre accuracy was 80.4% vs 91.4% for random matched movements. At 100% the ordering reversed. Both selected midpoints failed all 4096 new trials. Endpoints passed all. Independent scalar replay confirmed seed 442 still passed one step and missed all answers at two. Manager coordinated directly with a blind and project adviser and Treasurer. About ten minutes through analysis, 44 CPU fits of 800 updates, no token meter. Preserve this failure for replication. Close before any new training or general claim. [Replay](../../agent_shelf/EMERGENCE.md).
