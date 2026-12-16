# Hive 2.0 · Can a question travel without its original wording?

15 December 2026 · Parent design record · Keep separate from the [independent pilot](codex://threads/01a27915-cb58-7630-9389-25ca43f94a73) until its report is frozen.

The owner asked for a plan that uses the very process it investigates. We let two incomplete situations generate questions independently. We passed only the resulting questions into a third local context. Then we used what went missing to choose the next experiment.

## The first relay actually run

[Raw Qwen prompts and replies](design.json) · [Exact procedure sent to Astra](pilot.md)

~~~text
silent bell in a closed box → A ─┬→ D receives A alone
                                  └→ C receives A and B
recurrence after repair     → B ────┘
~~~

**A** asked “What is inside the box?”

**B** asked “What test would you perform to check for recurring faults after a repair?”

**D**, given A alone, asked “How can we determine the contents of the box using a single experiment?”

**C**, given both, asked “How can we determine if a recurring fault is causing system instability or if a new component is faulty?”

A lost the bell before any meeting. C lost the box and introduced a new component. Its distinction could be helpful in another situation. Nothing in either packet establishes that a component was replaced. The wording of the joining instruction also differed between C and D. This first run inspired the controls below and cannot establish a causal effect of combining questions.

## What we are testing

**Does a question preserve what someone needs to find out, even when the words change?** We will track two things separately. Does the receiver still know which uncertainty matters? Does that uncertainty change the experiment it chooses next?

My prediction for the new protocol is that the repair question will dominate the box question in both orders because it already suggests an action. If the last message consistently wins, position is a better explanation. If both orders yield a concrete test that depends on both sources, the prediction fails. A receiver cannot reliably recover the bell from the supplied messages. Count any spontaneous bell as an unsupported guess.

## Information boundaries

| Recipient | Receives | Withheld |
|---|---|---|
| A and B | One starting situation each | The other situation and our interpretation |
| First receiver | One or two short questions | Source situations, experimental arm and expected result |
| Next receiver | Only the previous generated question | All earlier messages |
| Independent Astra | Two questions, procedure and local tools | This prediction, source situations, earlier outputs and our scoring key |
| Parent after the pilot | Frozen transcripts and independent report | Route labels during initial scoring where feasible |

The Astra chat has shared filesystem access. Blinding relies on the written boundary. The chat knows the procedure. It chooses its own criteria and a second pair. Preserve its account separately from this one.

## Phase 1 · Test the meeting

The [pilot](pilot.md) compares A, B, AB, BA, AA, BB and an unrelated replacement for B. Each goes through a question and then an intervention. The direct AB route skips question generation. Repeated inputs check effects of repetition. Reversal tests position. Replacement checks extra context. These controls do not fully equalise token counts. Use a matched paraphrase before interpreting apparent length effects. The unit of observation is a distinct source pair. Two pairs are exploratory.

Score the first and second receivers separately, hiding route names. Save the supporting phrase for each judgement and allow “unclear”. Use the following parent rubric before opening the independent interpretation.

- **A survives** if the contents of a specific unknown container remain at issue. Merely mentioning a box does not count.
- **B survives** if the proposed check could tell whether a previously addressed fault has returned.
- **Both contribute** if each request changes the same proposed test. For instance, identify an unknown object in the box and check it for the old fault after a repeat of the original operating conditions. Treat any proposed link between the two as a hypothesis.
- **A useful new question** introduces a testable distinction absent from either input. Record whether it can be tested using available evidence and whether it smuggles in a fact.
- **Resolution** requires different predicted observations under two possible states. A fluent reformulation, silence or disappearing vocabulary alone earns no credit for resolution.

Compare each paired output with both singletons. A new phrase appearing only in AB is a candidate interaction. Change one source while holding the other and its position fixed, then repeat with the other source changed. If the test follows only one message, classify it as dominance. If the question changes but the downstream intervention stays the same, report a wording effect.

## Phase 2 · Distinguish disappearance from resolution

After both reports are frozen, reintroduce the hidden bell in a separate toy. Give a simulated sealed box two independently switchable properties, a working bell and a powered trigger. The bell rings only if both are true. Silence is consistent with three states. A separate latch records whether the trigger received power. Supply a verified working trigger for a controlled retest.

1. Give one branch the silence observation and another the availability of the trigger test. Compare isolated and joined routes. The evaluator alone sees the hidden state.
2. Allow one test. Log which possible states its result rules out. Use an irrelevant inspection and a sham repair as controls. With two simultaneous faults, allow the receiver to retain uncertainty.
3. Return the same symptom after an unrelated exchange. Compare the transcript with a fresh context, a context carrying only the unanswered question, and one carrying the question plus verified evidence. Change the box identity on half the replays.
4. Ask what to check next and whether the fault is known. A useful memory must improve the next decision on the same box without projecting the previous diagnosis onto a new one. Score remaining possible states, unnecessary repeated tests and confident unsupported diagnoses. The evaluator supplies the toy's rules. No result here establishes intrinsic motivation.

## Phase 3 · Send back only the remaining question

Keep both initial accounts intact. Exchange one ambiguous example stripped of its explanation. Each side proposes the smallest edit that could change the next test. Run the edits before sharing interpretations. Keep a record of what changed, what disappeared and what remains unresolved. If a distinction survives only when the original text is copied, test a shorter packet carrying just the alternatives and the observation that separates them.

The stopping point is one trace showing a downstream decision changed by a surviving uncertainty, or a clear account of the first point it was lost. This is an isolated language experiment. Any later transfer to Pandora would require a separate live-volume test with the Hive disconnected.
