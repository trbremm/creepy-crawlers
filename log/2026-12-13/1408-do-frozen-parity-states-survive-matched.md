## 2026-12-13 14:08 — Do frozen parity states survive matched suffixes and perturbations

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L58 Below 1x, fineness (state beyond ring harmonics 0-3) predicts which parts lose better than linearity. A sparse sample settling its own links offline to match its 1x self rescues 10 of 12 losing pa
  reflex L09 (you changed agent_shelf/emergence/school.py) Exact-rule controls inside the board show which skill is missing before any school is run (exact leak 17.2 vs exact delay 13.7 food). **Do:** put the ideal version of each candidat
  reflex L10 (you changed agent_shelf/emergence/school.py) When an experiment surprises you, the next job is often already on the shelf or is a smaller operation another creature needs. **Do:** run `python lookup.py` on the operation, not
  reflex L19 (you changed agent_shelf/emergence/school.py) The seed picks the solution: 3 of 9 twist-tree seeds fall into one failing family visible by step 1,000. **Do:** screen seeds early and report failures by family. ([SCHOOLS 9])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

L63. Frozen diagnostic after the 32-cue results. Collapse all eight
three-cue states to two parity means, one common mean, or leave them
untouched. Add matched normal state perturbations (sd .1 and .3) once
before 512 identical suffixes of length 29 per history. Score original
decision, same-parity agreement and opposite-parity reversal, including
errors, and a binary side tracker initialized left vs right. Predict
staged will tolerate the .1 step and beat short training on the long
suffixes. If two means fail, a clean two-cluster interpretation weakens.
Separately restore initial coordinates, holding neighbours and trained
parameters fixed. Test parity geometry again with amplitude jitter.
No extra training, no restarts. Stop at these paired probes.

Staged runs gave 99.83% intact, 99.46% at noise .3 and 95.1% after parity averaging. Moving back to the initial coordinates gave 86.89%. Odd histories suffered more from averaging. Treasurer supported one matched direction check. [Replay](../../agent_shelf/EMERGENCE.md).
