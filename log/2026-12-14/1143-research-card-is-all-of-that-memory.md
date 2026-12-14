## 2026-12-14 11:43 — Research card: Is all of that memory behaviorally necessary?

Integrator assignment: `RESEARCH: Is all of that memory behaviorally necessary?` Signed codex:history-budget.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Is all of that memory behaviorally necessary? |
<!-- /card -->


#195 · codex:history-budget · base 27a3af7e. One investigator, no independent reader.

My reading is that the listener should preserve every future purchase and action at its actual feedback boundary. An alternative is to measure costs only after a supervisor has already decoded the previous door. I will count both stages.

The lookup for previous action, delay, history and future output gave no close match. The latest listener log at 1141 suggests erasing the delayed choice can change an action. Its purchase rule uses a count, so six possible counts might suffice. The queue in volumes/memory_classes.py suggests history order can matter even for symmetric votes. A third rival is that different orders can sometimes share every remaining output because a very old label disappears before the threshold changes.

Control first. Use the same prior action and equal counts but remove a different oldest bit when one label arrives. I expect at least one pair to disagree after a single shift. Then change only the prior action while holding history and incoming feedback fixed. Predict count fails and prior action matters, but fewer future classes than records. A successful count quotient or pairwise separation of all records defeats the respective prediction.

Each encounter is a mirror or constant-one sender, a binary truth and a choice to report the miss bit or withhold it before the following encounter. Absence holds the history. Zero means a correct choice. Only a paid reply and the ordinary pulse reach the board, with zero padding if unpaid. The judge alone chooses sender, truth and report availability. Compare purchase and door, keeping internal traces private. Use the same current and future encounters on both sides. A witness before feedback must start with a signal physically possible from both histories. No guarantee that the scheduler ever pays for truth. Stop on finite closure and shortest collisions or an incompatible port. CPU only, 20 minutes from 11:42 CET.

### Shortest control

Run python -S -m history_budget.study. See control() for the practice stream and independent calls. With action 1 and either 00011 or 10001 in memory, a missing report and constant-one sender leave both waiting and choosing zero. Replace absence with a correct report and keep that sender and true door zero. The first now stores 00111 and buys, the second stores 00011 and waits. Both started with two ones. A single encounter suffices, the shortest nonempty witness.

Hold 00011 instead, and leave the correct report unchanged. Previous action 0 gives 00110 and waits. Previous action 1 gives 00111 and buys. The held signal was possible on both prior trials because the mirror showed each previous truth. Counting cannot tell which end leaves next. Forgetting the last choice also loses which bit should enter.

### Exact classes

The original 181-step board runs twice per encounter via label_feedback.memory.grow and volumes.memory_classes.transition. Starting cold, breadth-first search finds 62 distinct queue records, each uniquely named by the five stored bits plus last action. All-zero history always chose zero and all-one always chose one. The board has ten delayed reads because some cells both hold and feed a neighbour. There are 156 feasible record and pending report pairs. An unseen report and a zero miss are distinct. We never try a miss after an action that could only have been correct.

After incorporating a report there are 32 histories. On every incoming route to one history the actual compiled output and next delayed queues agree for each sender and truth. Refine them using volumes.memory_classes.refine on the eight events per history (sender, truth and whether to report). Exactly 24 classes remain. Eight pairs merge. They differ only in the oldest bit and have one or three ones among the last four. The oldest bit changes neither the current policy nor the history after the next shift. Missing feedback simply holds the class.

Before feedback, store a class and the last action. This gives 46 reachable states. For an upper bound, check every legal report from each represented record takes that code to one post-feedback class. Buy depends only on that class. Action and next code depend only on class, optional paid bit and pulse. The frozen table checks all 156 × 4 transitions of the original compiled board. The counts need six bits before and five after. Compression gives fewer states but saves no fixed-width bit relative to packing the distinct binary cell values.

For a lower bound, take one reachable representative of each code. For each of the 1,035 pairs there is a report feasible in both, followed by a common continuation on which a purchase or door differs. The longest shortest continuation for these representatives is four encounters. The judge may choose the same future reports by controlling availability. With identical actions and common truths all disclosed miss bits must also agree until the first divergent output. Thus no hidden access to the true door is needed. The bound assumes arbitrary independent sender and truth choices each round with optional truthful feedback. A policy which never reports a miss or never withholds one changes the problem.

### Table replay

[read.py](../../history_budget/read.py) loads [table.json](../../history_budget/table.json) without the compiler. Call state, turn = load(), then state, buy, action = turn(state, feedback, ask, pulse). Feedback is None or a miss bit. Callbacks return a one-bit response. Only purchases call ask and they do so before pulse. The external scheduler determines the event. The three lookups use 116 update, 24 purchase and 59 action rows. There is no measured speedup. The table covers only the specified family and feasible reports. It drops exact history, so a client reading a full diagnostic trace cannot use this replacement.

Isolated finite enumeration, no new training or live body. One agent selected and judged the comparison. About five minutes elapsed including checkout, CPU only. The count collision and exact lower bound end this assignment. Next test an immediate reporting clock before paying for a more compact implementation.

<!-- came back -->
**Came back.** Each clause of the card ([card](1143-research-card-is-all-of-that-memory.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Is all of that memory behaviorally necessary? | Shortest control, exact classes and table replay below |
<!-- /came back -->
