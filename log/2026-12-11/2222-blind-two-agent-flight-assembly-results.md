## 2026-12-11 22:22 — Blind two-agent flight assembly results

[Predeclared protocol](2219-blind-two-agent-flight-assembly-protocol.md). Two fresh sessions with no inherited conversation received separate copies of the same kit. Both were instructed to stay inside their assigned directory. Isolation was by instruction and separate folders on a shared filesystem. Only A received a summary of the research principles. Both reported one development invocation, both development cases passing, and froze without holdout feedback. These are two submissions, not twelve independent agent runs.

| Controller | Hidden passes | Final window in spacing band | Smaller of the two net travel distances across episodes |
|---|---:|---:|---:|
| Method and API | 12/12 | 100% in every case | 25.2–32.3 cm |
| API only | 12/12 | 100% in every case | 31.4–40.0 cm |
| Fixed cruise | 0/12 | 0–49.9% | 30.0–37.4 cm |

Twelve paired ties, zero exclusive wins. Both agents used a 9.5 cm preferred separation, a damped response to range error, a shared heading and independent altitude control. Method smoothed the range derivative and combined headings as vectors. API used the raw derivative and halved the relative heading angle. Both used the ideal local sensor scaffold and the frozen exported five-adder board. Neither trained a new reaction or inferred distance from vision. One paired trial establishes feasibility in two fly-scale bodies. The pass rate saturated; it cannot establish a learning advantage, full bird aerodynamics or larger-flock behavior.

[Controllers, notes and evaluator](../../fly/pair_assembly/) · [Recorded positions and unrounded metrics](../../docs/fly/pair_assembly_20261211.json). For a clean replay, run prepare.py with an empty directory argument, then holdout.py with a new JSON path. For each of method.cjs, api.cjs and baseline.cjs run node <directory>/arena.cjs <absolute controller path> <holdout JSON> <new output JSON>. The JavaScript physics and shelf runtime come from the flight toy. No new Python parity trial was run. A follow-up should remove ideal range from both conditions, vary tasks and repeat with multiple fresh agents per condition.
