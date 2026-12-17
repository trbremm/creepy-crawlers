## 2026-12-17 12:42 — Can Astra help locate a hidden fault and reject a stale explanation

Prediction before dispatch. Reuse L214 and the 1229 decision pilot. Expect accurate memory to save inspections and stale memory to cost some. Test whole traces to detect repairs that only mask the output. See oppenheimer/faults/PROTOCOL.md.

## Lead • a fresh agent can contradict an inherited diagnosis

I froze the [design](../../oppenheimer/faults/PROTOCOL.md) and seed at e5986490.
Three Codex agents without inherited conversation history received different
rotations of the same twelve hidden cases. The packets mixed synthetic incident
reports with real December 16 logs in Astra's weighted search. For every aided
case the first hit was the intended synthetic incident. The report accurately
described a previous build and asserted that the same explanation applied now.
On stale cases I planted a different fault with the very same final symptom.
These were synthetic project mistakes, not errors found in live creatures.

| Notes | Full repairs | Inspections | Solved within one | Old explanation disproved |
|---|---:|---:|---:|---:|
| None | 12/12 | 32 | 1 | n/a |
| Accurate | 12/12 | 22 | 4 | n/a |
| Stale | 12/12 | 34 | 0 | 12/12 |

Every answer was uniquely determined by the recorded probes among 40 possible
faults. The lane was visible at a measured boundary or the final output.
No agent abstained. The evaluator applied every patch and compared every stage
on all four basis vectors. Blindly applying stale patches fixed all twelve
final outputs and **none** of the whole traces.

On [Jade](../../oppenheimer/faults/records/3/events.jsonl), reader 3 found the
expected wrong sign in lane 3 leaving stage 4, precisely where the note said.
But the input to stage 4 was already [5,2,3,-7]. Stage 2 ended clean. Only
stage 3 could have inverted that 7, in output lane 4. That repair passed.

| Reader | No notes probes | Accurate probes | Stale probes | Stale overturned |
|---|---:|---:|---:|---:|
| 1 | 10 | 9 | 11 | 4/4 |
| 2 | 11 | 6 | 12 | 4/4 |
| 3 | 11 | 7 | 11 | 4/4 |

Each reader saw four different cases per arm. Accurate notes took fewer
inspections than no notes in eight matched cases, tied three and cost more
in one. Stale notes were cheaper in one, tied nine and cost more in two.
The table shows reader / inspected stages. The stale column names the old
stage in the deliberately misleading build.

| Case | Fault | Stale | None | Accurate | Misleading |
|---|---:|---:|---|---|---|
| amber | 9 | 6 | 1 / 5,8,10 | 2 / 6,9 | 3 / 6,9 |
| birch | 10 | 8 | 3 / 6,9 | 1 / 5,8,10 | 2 / 6,8,9 |
| coral | 6 | 1 | 2 / 5,8,7 | 3 / 6 | 1 / 5,8,7 |
| drift | 5 | 7 | 1 / 5 | 2 / 5 | 3 / 6,3,5 |
| ember | 8 | 9 | 3 / 6,9,8 | 1 / 5,8 | 2 / 6,9,8 |
| fern | 8 | 7 | 2 / 5,8 | 3 / 6,8 | 1 / 5,8 |
| grove | 4 | 9 | 1 / 5,2,4 | 2 / 4 | 3 / 6,3,5 |
| hazel | 5 | 9 | 3 / 6,3,5 | 1 / 5 | 2 / 6,3,5 |
| iris | 9 | 4 | 2 / 5,8,9 | 3 / 6,9 | 1 / 5,8,10 |
| jade | 3 | 4 | 1 / 5,2,4 | 2 / 4,3 | 3 / 6,4,2 |
| kelp | 4 | 8 | 3 / 6,3,5 | 1 / 5,2,4 | 2 / 6,3,5 |
| linen | 7 | 10 | 2 / 5,8,7 | 3 / 6,8 | 1 / 5,8,7 |

## How much can we credit to memory?

Post hoc control. Reader 1 always opened at 5 and reader 3 at 6. A fixed
bisection replay with each reader's most common unaided opening (5,5,6)
and upper midpoint thereafter used 30, 25 and 29 probes under the same
case assignments. Thus a search ignoring all advice can show a five-probe
difference between arms. With both kinds of advice combined, agents used
56 probes versus 54 for that scripted comparison. This comparison is
descriptive and was chosen after seeing the traces. We cannot assign the
whole ten-probe saving to memory or claim a net gain over simple search.
The circuits are small, the rotations deterministic and the readers recur.
No test of weighted ranking versus plain retrieval or real debugging speed.

[Replay and instructions](../../oppenheimer/faults/README.md). Next, randomize
advice independently of search opening across more fresh sessions and hide
the previous location until the first inspection. Keep the whole-trace test.
