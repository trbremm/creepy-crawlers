# Ouroboros • the first circle

[Can a familiar memory be false?](../ouroboros/seebug-truth/README.md) Try Seebug's alternative choices and deceptive feedback control.

[Memory or question difficulty?](../ouroboros/seebug-difficulty/README.md) Try Seebug's familiar decisions and frozen search probes.

[Which way is recall changing?](../ouroboros/seebug-trend/README.md) Reverse Seebug's reading of recent mistakes.

[Can a bug learn when to weaken a memory?](../ouroboros/seebug-learned/README.md) Try paired rehearsal and transfer.

[When Seebug lets go](seebug-recovery/README.md) compares feedback with a fixed schedule.

[Ouroboros II · Metabolism](METABOLISM.md) · [Ouroboros III · Energy profiles](ENERGY.md)

Can a distinction become an instrument for discovering another? **Yes, on a binary split decision.** A circuit rebuilt from answers replaced that decision during a new investigation. It identified a needed memory. That memory went into a second observer that chose when to spend a retry. The direct comparison was just as accurate and cheaper. This is a verification-pool lead.

[Observatory](https://trbremm.github.io/creepy-crawlers/ouroboros/) · [Lab](https://trbremm.github.io/creepy-crawlers/ouroboros/lab.html) · [18-line map and branch receipts](MAP.md) · [Frozen predictions and log](../log/2026-12-14/0832-ouroboros-finds-a-longer-question.md) · [Raw evidence](evidence.json)

## Replay

From the repository root with Python 3.13 and Node 22.17 or newer, run `python -m ouroboros.check`. The command runs [the isolated fixture host](run.mjs) and compares the deterministic report with the archive. For a live bench run `python -m http.server 8764 --bind 127.0.0.1 --directory docs` and open [the lab](http://127.0.0.1:8764/ouroboros/lab.html). With Playwright and Chrome installed, run `python ouroboros/browser.py http://127.0.0.1:8764/ouroboros/`.

Choose **Four steps, inverted**, finish the run and leave the starting input alone. Under **Give it one more question**, forget the last lamp. The alarm spends its retry on step two while the lamp is still high. Restore Echo + difference and retry. The change on step five now buys the missing histories. Open the genome. Repeat with the state naming box off.

## Who did what

1. **Mirror.** The outside researcher selected the actual two-bit inequality port of [the observer](../docs/ouroboros/learner.js). The learner saw four answers in 00, 01, 10, 11 order. All rows were used. There is no held-out row. It tried four leaves and 448 ordered calls, retaining one cheapest tree per truth vector. Wires and constants cover four functions, one selector reaches twelve, two reach sixteen. The new word for 0110 expands to `pick(a,pick(b,0,1),b)`. The first pin chooses the second when high. [Shelf search](../basis/language.py) independently recovers that tree, or one half-adder digit with its third input low. Picking the basis already supplies universality.
2. **Discovery.** Each query starts cold and returns a bit stream. Cache only the last bit. Start with histories through length two, their one-step successors and endings 0 and 1. Only the selected split port compares answers to decide equivalence. If two merged histories disagree after moving down the same edge, prepend that edge to the distinguishing ending. Add unseen successor classes and repeat. On delay two, start and 1 both answer 00 to the two initial questions. After 0, asking 0 separates them. The learner constructs the ending 00. Its two-step output was already in the cache. This is a new use of observations, not spontaneous invention of the probe policy.
3. **Construction.** Assign the cold class zero and each representative a binary index. A fixed compiler expands next-index bits and output as conditional trees. The number of bits follows the discovered partition. The declared grammar supplies constants, bit inputs, ordered calls and previous-tick links initialized to zero. A genome's split field records the builder. Only cells run in the finished copy. The one-step child is `s0=x, y=~s0`. It can be loaded on its own with `basis.language.network(cells,'x',{'pick':'01010011'})`. See examples.echo.child.genome in the archive. No new primitive or autonomous type system appeared.
4. **Second bite.** [The composer](../docs/ouroboros/alarm.js) wires the split's arguments to ordered pairs from 0, 1, current input and the acquired echo. An external change monitor provided examples 001 → 001 and 110 → 101. Two of sixteen wirings fit, exchanging the arguments. Both pass every reachable edge. The acquired alarm observes world replies on a supplied pulse 100000. Ignore the first sample, then use its first flag to buy one new search including the observed prefix. A fixed host handles resets, arbitration and retry. The alarm sees no expected answers. The product judge never chooses training probes.
5. **Transfer.** [The independent judge](check.py) runs after Node exits. It compares the inferred table and the frozen genome compiled by basis.language.network to a separate Python transition law. A second backend rewrites every pick as two digits before volume compilation. It checks the complete reachable product from cold reset, or saves a shortest failing word. The alternate basis changes anatomy. Both share the volume engine. The browser executes the original trees synchronously, checked on a separate trail and through controls. This measures external bit behavior. It establishes no shared physical geometry, damage tolerance or internal equivalence with a language model.

## Results and costs

| Test | Rebuilt | Direct | Always merge |
|---|---:|---:|---:|
| All labelled binary two-state tables | 256/256 | 256/256 | 112/256 |
| Identity, echo, two-step delay, parity | 4/4 | 4/4 | 1/4 |
| Four-step delay before challenge | fail | fail | fail |

These are complete tables with two possible destinations and two outputs on four edges, including unreachable states and duplicate external behaviors. Fixtures overlap this family. No random training or independent sampling claim. Disabling only the 01 row passed 231/256. Swapping the ordered pair restores that witness. Mixed orientations still split. Direct and rebuilt generated identical traces. Direct bypasses the proposed circuit, although the harness also prepares its metadata in control arms.

| Cold construction | Resets | Input ticks | Split calls | States | Compact JSON bytes for cells before relabeling | Volume steps per tick, pick / digit |
|---|---:|---:|---:|---:|---:|---:|
| Echo | 30 | 98 | 192 | 2 | 20 | 2 / 2 |
| Delay two | 38 | 138 | 299 | 4 | 31 | 3 / 3 |
| Parity | 30 | 98 | 192 | 2 | 82 | 34 / 74 |
| Delay four, mistaken | 30 | 98 | 298 | 1 | 7 | 1 / 1 |
| New search after pulse | 145 | 884 | 14611 | 16 | 909 | 405 / 2165 |
| Inverted new search | 145 | 884 | 14611 | 16 | 935 | 421 / 2309 |

Each successful repair also paid the original 30 resets and one six-tick challenge. Counts exclude separate verification, teacher calls, rendering, repeated control runs and the host code. The run harness shares one mirror for the sweep and regenerates it per challenge. Discovery is capped at 512 distinct probes per fit, length 18 and 32 rounds. A budget exit is inconclusive.

**False consensus.** A silent lamp and delay four agree on all 30 initial words. The copy predicts zero at 10000. The world returns one. A blocked sensor could give the same training data. The observer cannot decide between those causes. Changing the world in the bench tests a frozen copy, not automatic detection of drift.

**One retry.** Both ordinary and inverted repairs pass 32 reachable edges on each backend. Removing the alarm's split prevents both. Clamping only its echo succeeds on the low baseline and fails on the high one. Forcing the raw trigger restores both. A simpler direct prediction-error trigger succeeds on both too. This establishes participation within this wiring, with no advantage over that alternative. The external pulse did the essential exploration.

**The expensive accident.** Admission order scrambled the state labels. [Sorting by observed future bits](../docs/ouroboros/encoding.js), flipped relative to the cold replies, changes only the encoding. On the same frozen discoveries, the four-step copy shrinks to four memory wires and a readout, five steps on both backends. Inversion still costs a final gate, 13 / 23 steps. The researcher proposed relabeling after seeing the cost. The compiler did the folding. The organism supplied the distinguishing answers.

## Boundary and next decision

The owner set the question. The research team fixed nine design choices across generations — target port, bit interface, reset semantics, basis, search family, starting horizon, pulse, retry policy and acceptance test. No manual decisions inside a run. Rebuilt ports replace two external functions in the mounted path (difference and change). Their reference implementations remain teachers and controls. The learner chooses expressions, histories, suffixes, class count and alarm wiring. Handwritten algorithms supply every search, merge policy, ordering, memory timing, code generation, cost criterion and stop. No evidence of declining external design effort. Levels 0–4 have bounded examples, 5–6 cover a witnessed inconsistent merge and composed test, 8–9 cover these two ports. Level 7 remains open for a self-proposed useful language extension. Level 10 remains open.

## One question after silence

[Follow-up](../log/2026-12-14/0843-can-an-inherited-echo-ask-after-silence.md) • run `python -m ouroboros.question`. Cambrian's Scientist cannot ask a distinguishing question when silence is its only model. Give it one to six repetitions of the acquired echo. Silence and depths 4, 5 and 6 survive. It chooses 100000 by minimizing the largest surviving group across all 64 generated six-bit words, with lexical tie breaking. This independently computes the pilot pulse from supplied families after we had seen its value. It spots both actual delays 4 and 5, against 48/64 and 32/64 for uniform words.

Then hide a detector for each of the 32 five-bit patterns. Only two respond, almost the same as random (126/2048). Both responses leave one compatible explanation and both are wrong. A separately budgeted, externally designed check preserves the first bit and flips the rest. It rejects both false fits and retains both true delays. The other 30 still hide. The extra cost is substantial even before the held-out tests. The chooser simulates six echoes over 30 training inputs and 64 candidates, 2,892 ticks for one real probe. No reduction in outside design decisions is established.

**Horizon control.** The same chooser found no separating six-bit word for silence versus depth six. Supplying a seventh tick exposed 1000000 as a split (128 more candidates, 5,376 simulated echo ticks). The host supplied the extension. **Resume** by removing the host decision. Can the investigator tell when to buy more time versus a new hypothesis, given a trigger outside the delay family?

[What must a temporary connection remember?](../log/2026-12-18/1205-return-seams.md) Test nested returns with `node ouroboros/return-seams.mjs`.

[Try the live return pupil](../ouroboros/seam-school/README.md) with `python -B -m pandora seam --stream 0 4 7`.

[Try mixed-length recall](../ouroboros/convergence/README.md) with `python -B -m pandora seam --reader strain --edits E1 W1 E0 --returns 3`.

[Move a memory between two silent volumes](../ouroboros/contact-memory/README.md) and test which earlier touch follows the contacts.

[Read the same three edits twice](../ouroboros/reread/README.md) with a learned probe setting.

[Ask for one earlier edit](../ouroboros/rail/README.md) using the same motor tissue at every depth.

[Recall an event by a learned cue](../ouroboros/meaning/README.md) without supplying its position.

[Steer Seebug from a recalled event](../ouroboros/bug-consequence/README.md) with one-bit training feedback.
