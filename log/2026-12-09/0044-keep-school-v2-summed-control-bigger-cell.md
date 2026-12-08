## 2026-12-09 00:44 — KEEP school: v2, summed control, bigger cell, curriculum; one seed on the shelf; toy page


Follows LOG 2026-12-09 00:04 (v1: 1 of 3 seeds, 8/10 webs). Same test throughout: `spider/keep_eval.py` on fresh frames 500-509,
radii identical across arms, spiral at density 0.5 / 1 / 2 / 3 (jitter 0.05); `spider/keep_summary.py` -> `spider/results/keep_summary.json`.
Good web = >= 4 laps, no self-crossing, every spacing on a radius >= 0.2 m. **Bar for the shelf: >= 9/10 good webs at 1x.**

| arm (3,000 steps per round) | seeds | RMSE to teacher | good webs at 1x | 0.5x | 2x | 3x |
|---|---|---|---|---|---|---|
| v1 (LOG 00:04) | 1-3 | 0.19 / 0.10 / 0.18 | 2 / 8 / 2 | 0 / 2 / 1 | 0 / 5 / 0 | 1 / 6 / 0 |
| v2: teacher-mixed DAgger (beta 0.5, 0.25, 0.1), 4 rounds | 1-4 | 0.19 / 0.12 / 0.14 / 0.17 | 1 / 5 / 2 / 1 | 0 / 2 / 1 / 0 | 0 / 3 / 0 / 0 | 0 / 3 / 2 / 0 |
| **summed links** (AVG=0, density 1 only; control) | 1-2 | **0.086 / 0.025** | **10 / 10** | - | - | - |
| bigger cell [P, F, P, P], averaged | 1-2 | 0.17 / 0.16 | 6 / 2 | 3 / 1 | 3 / 1 | 3 / 1 |
| **curriculum**: density 1 for 1,500 steps, then 1x-3x only (MSV=1,2,3 CURR=1500), averaged | 1-3 | 0.19 / 0.080 / 0.077 | 2 / 8 / **10** | 0 / 2 / 3 | 0 / 5 / **9** | 0 / 6 / 7 |

Spacing of the good webs: 0.44-0.52 m (asked 0.45; hand rule 0.48-0.51). The summed control is not tested off density 1
(it breaks the averaging rule; its numbers are only the comparison).

**What this says.**
- The job is learnable by this small cell: with summed links at one density, 2 of 2 seeds match the hand rule (10/10, RMSE 0.025-0.086).
- The **mixed-density school** is what costs the precision (RMSE 0.10-0.19 in 9 averaged seeds of v1, v2 and the bigger cell),
  and a spiral copies each lap's error into the next, so a small steer error becomes a crossing. Same story as the averaged seek
  cell (LOG 12-08 17:32): chains take the rule, cells lose precision. A bigger cell did not help; more DAgger did not help.
- The **curriculum** (as the eye stack's, SCHOOLS.md item 5) plus dropping 0.5x from the mixture rescued it in 2 of 3 seeds
  (RMSE 0.077-0.080). Seed 3 (`keep_c13_avg_s3`) passes the bar: 10/10 at 1x, 9/10 at 2x, 7/10 at 3x, 3/10 at 0.5x. Seed 2: 8/10.
  Seed 1 fails in every recipe (2/10 at best except summed): a bad start, as seed 1 of the lamina.
- **Shelf:** `keep_c13_avg_s3` ready; every other keep part saved with `held` and its web scores in its JSON. Rate: 1 of 3 for the
  recipe that is on the shelf, 1 of 12 averaged seeds overall.

**Toy.** `docs/spider/` (new page, drawn with `docs/style/pyro.js`): the web built live by the same parts in JS. Keepers to pick:
hand rule, KEEP seed 3 (default), seeds 2 and 1, the first school's seed 2, the summed control. `node docs/spider/check.js <keeper>`
against Python's run on frame 1: hand, keep_c13_avg_s3 and the v1 parts within 1 mm over the whole web (8,100 ticks), same glue count;
the summed control drifts to 5 mm at tick 7,120 (float order), same glue count. The toy's frames come from a JS generator, not numpy's,
so they are not Python's frames 1-10.

**Code.** `spider/keep_school.py`: AVG, LAYV=big, VER=_v2 (BETAS), MSV, CURR; parts named `keep<ver><tag>_s<seed>`.
`spider/keep_eval.py`: reads each part's layout from its JSON. `spider/keep_summary.py` (new). `spider/export_js.py`: labels.

**Next.** GAP school (pick the widest gap with a ring part on the hub, then the Seer does the rest, and the last hand rule of the radii
goes). Then prey on the web (the web as a drum skin). A question for the owner, not acted on: whether precision cells like this one
may be schooled at 1x-3x with a curriculum as the standard recipe for cells (it is inside the rule; it narrows the density range).
