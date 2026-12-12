## 2026-12-09 22:00 — Clown world: trace-back chunks (first try, paused)


Owner 21:58: "some sort of tree balancing when short steps reach a goal, to trace back and create a shorter path to be used as a higher
abstraction". Then 21:59: move forward with energy (foundational work) and let the other lines wait; this line is PAUSED after this entry.

**Design.** `decide/clown_show.py DOOR=1`: every trick starts at the same entrance, thorns stay put. Hand `trace`: the bug knows nothing of
its position; it adds up its own steps (path integration, heading noise PIN=.05 rad/tick, per-trick compass drift PDRIFT=.05 rad). On
reaching the goal the wandering path is folded into one net step from the door (the trace-back) and stored as a chunk; near chunks merge
(count-weighted mean, so reuse refines it). Next trick: walk the most-used chunk in one go, then probe. Prediction: close to the exact-spot
memory scaffold (`full`) when tricks repeat; no help when they rarely do. Runs were made just before this entry was written.

## Results (48 worlds x 12 tricks, worlds 9000+; time to goal s, late = second half of the show; s.e. 1.2-2.1)
| show | search | chunk (first heading) | full (exact spot) | trace (folded path) |
| one spot, repeats 95% | 35.8 | 23.8 | 13.5 (late 10.8) | 16.1 (late 11.7) |
| two spots, repeats 60% | 36.8 | 31.9 | 33.7 | 36.2 |
Files: `decide/results/clown_show_door_k1_p0.95.json`, `..._door_k2_p0.6.json`.
- With one repeated trick the folded path works nearly as well as knowing the exact spot, with no position sense (late 11.7 vs 10.8 s).
- With two spots and 40% new tricks it does not pay: it always walks the most-used chunk, which is often the wrong one, and a wrong guess
  costs here. Needs a cue to pick the chunk, pain, and trust (PLAN steps 13-15).

## Next (when the line resumes)
Path integration from shelf parts (two two-way counters for x and y, PR 92) in place of the scaffold sum; sub-chunks (fold the path at
each warm turn, a tree of shortcuts); pick a chunk by cue; pain; trust/dopamine. See decide/PLAN.md step 16b.
