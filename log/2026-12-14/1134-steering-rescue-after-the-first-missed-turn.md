## 2026-12-14 11:34 — Steering rescue after the first missed turn

Owner: `RESEARCH: Can an observed mismatch trigger a local repair without restarting the simulated individual? Test same rolling twin and controller state, require causal evidence before any swap, no oracle feeding action. Compare no repair, restart, delayed repair and wrong intervention.` Signed codex:steer-rescue.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can an observed mismatch trigger a local repair without restarting the simulated individual? |
| 2 | keep | Test same rolling twin and controller state |
| 3 | keep | require causal evidence before any swap |
| 4 | keep | no oracle feeding action |
| 5 | need | Compare no repair |
| 6 | need | restart |
| 7 | need | delayed repair and wrong intervention |
<!-- /card -->

Coordinator assignment #192 at 03d4ed3ac99e76804d07db6196dd5fd35d682bc6. Simulated only. I take repair to mean restoring subsequent turns on the moving body. The stronger reading, exact recovery of the original path, calls for a command and position comparison after the first wrong push.

**Rivals.** The 1130 Babel steering record suggests one stale constant can pass the only rewarded trial. A new constant after the adapter could look repaired until the next turn. The robot parts shelf suggests a reset might help just by restarting the flash ring. The compiled relation gene instead allows a one-instruction change while preserving the original ring and heading. A fourth possibility is that seeing the wire before a push is necessary to preserve the path. Lookup for steering repair missed turn returned no specific part. Use the existing typed relation, signed clock, latch, stroke and twin.

**Prediction.** Run the failing constant first. Both starts should miss their turn on the 136 or 160 pulse. After a nonzero command has the wrong sign for the controller's own heading, replace only the constant speaker by the compiled straight speaker starting next tick. Expect later turns, a shifted path and no phase slip. Compare a controller restart, a further eight-tick delay, no repair and changing only the downstream adapter. A frozen downstream unary function has one input under a stuck speaker and cannot recover both headings. Try observing the internal mismatch even when the motor is quiet. Expect an earlier alarm and no position error unless the changed heading immediately triggers a stroke. Reject the account if the straight swap loses phase or a fixed downstream map covers both headings.

**Clock.** Start 11:32 CET. Stop after these matched trials or at a blocked port. One investigator, no independent reader. No live hardware, training or delegated work.

## One instruction before the next push

Run python -m steer_rescue with Node 22 from the root. [Runs](../../steer_rescue/results.json) contain count, first and last tick for each mismatch. Commands are compared with the separate fixed controller. Motion differs if either position or velocity differs. Bad counts a nonzero command disagreeing with this animal's own heading. Phase counts commands off the original eight-tick lattice.

Two reused schedules of 400 controller ticks at 40 plant steps each. The second parks on 8, 24 and 80. Each episode has its own moving twin and continues with the same twin after intervention. Table entries give first schedule / second schedule.

| Intervention | Observed turns | Wrong pushes against own heading | Commands differing from reference |
|---|---|---|---|
| none | none / none | 33 / 30 | 17 / 17 |
| change downstream adapter | 144 / 168 only | 15 / 12 | 17 / 14 |
| restart controller with spare | 137,289 / 161,313 | 1 / 1 | 66 / 60 |
| wait another eight ticks | 152,304 / 176,328 | 2 / 2 | 6 / 6 |
| swap after wrong command | 144,288 / 168,312 | 1 / 1 | 3 / 3 |
| swap after wire mismatch | 136,272 / 160,296 | 0 / 0 | 0 / 0 |
| healthy from start | 136,272 / 160,296 | 0 / 0 | 0 / 0 |

**The moving twin.** The stuck speaker sends zero. At tick 130 or 154 the internal heading first disagrees with that wire. Replacing the speaker on the following tick preserves all 800 commands, positions and velocities. The same alarm stays quiet on the healthy twin. If the detector waits for an actual wrong push at 136 or 160, the next push turns correctly, yet motion differs at every sample from that first error through 399. Restarting only the controller puts 33 or 30 pushes off phase. The downstream intervention buys one turn. All four fixed unary adapters map a constant to a constant and cannot transmit both headings.

**Local intervention.** [Simulation](../../steer_rescue/twin.mjs) records complete episodes before creating a reference for scoring. The monitor can see the heading latch and either the first speaker output or the command. It compares two bits on the wire, or checks the sign of a nonzero push. A first discrepancy arms one intervention for the next tick, plus eight for the delayed arm. None of the animal's commands uses the reference, world labels or future observations.

**State and cost.** [Compilation](../../steer_rescue/__main__.py) uses the Babel trial genomes. The loader asserts identical schedule layout and exactly one changed instruction at word/s0 for the straight spare, or word/s1 for the wrong adapter. The live patch replaces one prepared select. No history is copied. The same stepper retains its tick, ring, heading and two history buffers. Only the restart arm recreates it. Each controller still executes 29 scheduled operations per tick. The two extra taps, monitor, one-shot timer, spare choice and schedule surgery are supplied externally, as are the precompiled alternatives. Their cost is outside those 29 operations. The detector assumes a straight code at this seam. A legitimate crossing may disagree with heading. No general fault localization, physiological repair or new learned part is implied.

Matched comparison completed about 11:36 CET. Independent say-back unavailable. [Next question](1135-next-card-steering-rescue-without-internal.md).

<!-- came back -->
**Came back.** Each clause of the card ([card](1134-steering-rescue-after-the-first-missed-turn.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can an observed mismatch trigger a local repair without restarting the simulated individual? | Table, swap after wrong command |
| 2 | Test same rolling twin and controller state | State and cost, same stepper |
| 3 | require causal evidence before any swap | Local intervention, first discrepancy |
| 4 | no oracle feeding action | Simulation, experiment before score |
| 5 | Compare no repair | Table, none |
| 6 | restart | Table, restart controller |
| 7 | delayed repair and wrong intervention | Table, wait another eight ticks and change downstream adapter |
<!-- /came back -->
