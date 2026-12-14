# Shelf cards and role map

All measurements below come from [experiment 149](README.md) and its [finite tables](report.json). “Shortest” means among tested forms. No globally minimal or universally reliable linguistic instruction was found. Operations have names for reuse, with no claim of irreducibility.

## Genome

Each JSON row defines one fresh output from prior names. The immutable input is an ordered triple of distinct assignments. External name order binds claim, trace and noise independently of display order. Data dependencies carry values. Row order schedules computation. A named history edge additionally transmits a completed prompt. Writing the same name twice, reading an unknown prompt or failing to end at stop rejects the program. The current backend is closed over measured strings. Custom graphs may wire known calls differently. No loops, tools or arbitrary code. Edit a copy of [review.json](review.json), then pass its path to --genome.

| Row after output name | Contract |
|---|---|
| place, scene, role, keep/first/middle/last | scene → scene |
| read, scene, role, fresh/bare/exact/prior read ID | scene and optional history → bit |
| different, left bit, right bit, exact/smol/literal/selector | bit pair → bit |
| stop, bit, action if zero, action if one | bit → terminal label |

Selector requires the Python callback demonstrated in test_school.py. History sharing requires identical ordered scenes. The machine retains sources for inspection. Downstream operations see only their declared inputs. No costs, labels or ground truth enter model prompts.

### Place a reference

Intended effect is to alter accessibility without changing truth. Stable removal and insertion use only the requested identifier and slot. The controller must already know how to identify a row. Zero extra prompt tokens. No linguistic instruction needed. Preserves name/value pairs and relative order of other rows, loses original rank without a saved index. Keep is neutral. Placing the same target twice is idempotent. Placing different targets last is order sensitive. Restoring the saved rank inverts the permutation. Can wrap either read independently, so it also transforms an operation description before execution.

On ABC, placing only the first requested fact last lifts first-bit accuracy from 37 to 45/48. On review it drops from 42 to 33. Putting noise last instead of the second target reduces ABC verdicts from 39 to 27. A layout rule is a conventional adapter. A learned attention router would have to preserve the same mapping under name and position changes.

### Read a named value

The target projection is a single bit independent of the other assignments. Requires syntax familiarity, identifier binding and binary decoding. The shortest queried surface is a bare identifier on a Python continuation line, 21 tokens including context. Standard print(x) costs 24. A literal zero query at 24 tokens is a neutral task control, a redundant pair of parentheses around x is a tokenizer-length-matched rewrite. No tested form reliably achieved projection across all sets. On ABC bare first-name retrieval got 41/48 vs 37 for print and 35 with redundant parentheses. The bare placed pair got 36 verdicts vs 39 for print.

Drops two values and the address unless carried separately. Placement and prior replies interfere. With both targets last, flipping only noise changes the pair in 8, 6 and 9 of 24 comparisons. Repeating inside the transcript can change the answer. Replaying a reset lookup is deterministic by construction. No inverse without side information. Pair with a second separately addressed read and difference. Exact dictionary lookup gives the reference, with all 144 end decisions correct in the conventional graph. Archived Qwen demonstrates a separate English realization on ABC only.

### Expose or isolate a prior reply

The read mode is the memory edge. Fresh supplies nothing. Shared appends the chosen digit, newline and next question to the first prompt. Model must interpret a transcript. The second call costs 32 vs 24 input tokens. It preserves the previous query and digit, losing alternatives, confidence and hidden activations. Reset drops this edge. It cannot undo decisions already made. A forced reply is an alternative implementation for intervention. On review, changing only that digit flips 25/48 second answers. Shared order changes 8 verdicts. Isolation makes independent scheduling commute under the symmetric exact join. Multiple repeats and long-term persistence remain unknown.

### Compare for difference

Two binary reports produce one bit. Equal inputs map to zero. This preserves disagreement under simultaneous complement and exchange. Loses absolute values and which source erred. Exact XOR with a retained operand is its own inverse. A lone flag cannot reconstruct the pair. The shortest tested model surface is literal u ^ v in print, nine input tokens, correct on 2/4. Named assignments cost 20 and get 3/4. Both need an understanding of the operator. Archived Qwen got 4/4 in its own grammar. The conventional operation and frozen selector with complement wiring need no language tokens. The latter realizes the same truth table. A direct joint expression can interfere with both retrieval and comparison. Parentheses and cancellation tests are in the report.

### Stop on the finding

A conventional branch preserves the flag if terminal labels differ and discards the source at the action port. No linguistic instruction, token cost or latent judgment. Swapping labels reverses the action. Terminal execution precludes repetition. Depends on the caller's action convention and the reliability of both reads. False alarms and missed discrepancies are counted separately. This models choosing between two outcomes. It supplies no evidence of learned restraint or knowing when information is sufficient.

## Existing workflow as a program

These are candidate decompositions. Only the bounded Reviewer runs here. Terms beyond the cards describe gaps. Director and Integrator use the local routing and lantern examples as interpretations, since no equivalent top-level role briefs were found.

| Specimen | Proposed sequence | What can go wrong |
|---|---|---|
| [Research Manager](../../RESEARCH_MANAGER.md) | Bind question and stop, fork advice, compare predictions to result, choose next observation | A higher score can displace the owner's aim |
| [Specialist Coordinator](../../SPECIALIST_COORDINATOR.md) | Isolate initial judgments, save both, share objections, select a discriminating case, return evidence | Early history can correlate errors |
| [Treasurer](../../RESEARCH_MANAGER.md#treasurer) | Bind cost and alternative, predict marginal value, compare to stop, revise | More calls can masquerade as better routing |
| [Reviewer](../../REVIEWER.md) | Bind claim and source, read independently, compare, close or challenge | Two false readings can agree |
| [Supervisor](../../SUPERVISOR.md) | Preserve aim, assign port, read handoff and live path, compare, redirect or stop | Duplicate review adds little with identical inputs |
| [Director](../routing/README.md) | Identify task, select capability, route and inspect result | Role names need not predict behavior |
| [Integrator](../lanterns/README.md) | Bind interfaces, orient outputs, compose, check at consumer | A lossy join can hide a locally correct part |
| [Sandbox Manager](../../SANDBOX_MANAGER.md) | Freeze boundary, isolate construction, audit independently, preserve odd result | A shared answer before audit weakens independence |

This investigation itself instantiated isolated predictions, later exchange, a resource decision and replay. The order was consequential in the toy. There was no randomized comparison of the human-scale workflow. Identical reset reads are redundant here. Changing the context can remove redundancy while introducing interference. A comparator without two trustworthy inputs has limited value. Production roles remain the unmodified reference.

## Where the analogy earns a test

- **Linguistics and cognition.** Reference and salience can diverge. Hold facts constant and rotate the named line. [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) motivates a position intervention. These tiny transcripts do not replicate a long-context study.
- **Information theory and mathematics.** Equality of messages defines classes. A downstream question survives exactly when it is constant on each class. The pair-to-difference map respects simultaneous complement. The same quotient fails if one operand is overwritten before comparison, as 00 and 11 show. Retain the index when the next operation may need it.
- **Neuroscience and geometry.** Reordering resembles routing. Suppressing a distractor would predict invariance to its flip, which fails here. No activation or inhibition mechanism was identified. The learned selector supplies a concrete conditional route. Complementing both operands cancels at the exact join.
- **Programming languages.** Separate the contract from rendering and make effects on history explicit. [DSPy](https://arxiv.org/abs/2310.03714) motivates optimizing a composed program. Here the grammar has only 16 placement choices, with exhaustive evaluation.
- **Education and reasoning.** A student can get the final answer right twice for the wrong reasons. Test the intermediate readings and a transfer case. The next useful question is whether an adapter chosen for low distractor sensitivity also preserves discrepancy detection on unseen names. Freeze the cost of a missed discrepancy first.

The next research threshold is a new task with a different downstream question. Preserve fresh cases for it. No claims yet about general perspective taking, motivation, reasoning strategies, learned instruction discovery, role superiority or autonomous shelf growth.
