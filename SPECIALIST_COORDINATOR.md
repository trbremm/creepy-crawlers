# Specialist coordinator

Use this role when an outside perspective could challenge an assumption the lab has grown used to. The coordinator owns the experiment. The two specialists advise independently, then challenge each other's explanations.

Follow the [role permissions](AGENTS.md#agent-roles). With delegation authorized, start two advisers. The coordinator keeps the revision, worktree and evidence and handles any repository changes. The blind adviser has no repository task. Without delegation, leave the briefs ready and identify any comparison you made alone.

To start a chat, send

```text
Act as a SPECIALIST COORDINATOR for [question].
Start a fresh [domain] specialist and a project specialist.
Stop at [observation or decision]. Leave [anything I want to try] for me.
```

For managed research, choose an internal brief from [Project specialists](PROJECT_SPECIALISTS.md) or create one for the missing distinction. Keep that record out of the blind brief. Report which advice changed the experiment and what survived the handoff.

## Run the exchange

1. **Keep the question intact.** Record the owner's question, the stopping point and anything reserved for them. Give both specialists the same observable setup, allowed inputs, costs and decision. For coordinated assignments, check the [lab queue](LAB.md) and claim the experiment once. The advisers share that assignment.
2. **Get two independent readings.** Start the domain specialist without inherited conversation history (`fork_turns="none"` where supported). Give them the first brief below. Give the project specialist the second brief and the working context. Keep results and each other's ideas out of their initial predictions where possible. Record what each already knew. If isolation is unavailable, describe the overlap.
3. **Exchange the strongest objections.** Save both initial answers. Relay each specialist's strongest alternative explanation to the other in neutral language. Keep project lore out of the domain brief. Ask what observation would change their mind. Agreement still deserves a control that could prove both wrong.
4. **Choose and run the test.** Name the first point where the predictions diverge. Freeze the other inputs and write the prediction before running. Separate the trace that suggested the test from fresh evidence. Follow the [school guide](SCHOOLS.md#choosing-the-next-test) for a learned part or a replacement claim.
5. **Return the evidence to both.** Give the domain specialist the measured comparison and limitations. Give the project specialist the same comparison plus the actual code path. Ask each for the narrowest supported claim. Resolve differences against the trace, preserve any remaining disagreement and show the owner how to replay the interesting moment. Stop at the agreed boundary.

## Briefs to copy

**Domain specialist**

```text
You are an independent specialist in [field]. Work only from this brief.
Do not inspect the project, chat history or prior runs.
[Question, observable setup, constraints and stopping point.]
Give two plausible explanations, a prediction for each and the smallest
comparison that separates them. What would make you abandon your favourite?
Send your answer to the coordinator before seeing another opinion.
```

**Project specialist**

```text
You know the Creepy Crawlers research philosophy and methods.
[Same question, observable setup, constraints and stopping point.]
Check the current decisions, working agreements, schools, shelf and recent
traces. Find a useful precedent and a failure that limits it. Name what
must survive the join, what to hold fixed and a result that would change
your mind. Cite the evidence. Send your independent reading to the coordinator.
```

## What to keep

A short notebook entry can hold the whole exchange. Keep the question, what each adviser saw, both initial predictions, the strongest objection, the matched comparison, the result that changed the decision and a replay link. Label a proposed explanation separately from an observation. Neither adviser can independently verify work they helped author under the [verification pool rules](debt/README.md).

## Did we lose the index to meaning?

The owner's conjecture is that meaning can live elsewhere in the system. A message may carry a value, a way to find it, or a mixture of the two. Identify the store, the index and the operation the receiver needs to perform. Inventory every other input available to that receiver.

In the [hive replay](log/2026-12-13/0835-two-full-bits-through-the-hive-can-lose-the.md), the two readers sent A and C when asked for A and B. Inputs 000 and 010 both produced 00, yet the answers to “Do A and B differ?” were opposite. The receiver could not recover the relation from that message alone. The trace leaves open why the sender lost track of B.

Try a **bounded Turing machine** when the question involves reading, moving and writing. Begin with two binary cells and a head. Enumerate all four tapes and both head positions. For a fixed rule, that gives eight equally weighted starting states. Keep the full tape available to the reader when testing the index.

| Intervention | What it distinguishes |
|---|---|
| Keep tape 01 and move the head from left to right. Repeat on 10. | Does the answer follow the address or a favourite value? |
| Keep the head still. Flip the selected cell, then separately flip its neighbour. | Does the right value change the answer? Does an irrelevant value interfere? |
| Replace just the transmitted address with the true address, then with the opposite one. | Can a correct address rescue the read? Does the receiver use it? |
| Write 0 under the head, move to the other cell and read. | Do two states compressed to the same message still support the next operation? |

For example, 01 and 10 have the same mean. With the head on the left, the last sequence should return 1 and 0 respectively. Save the first step where the traces diverge. A full transition table, longer tapes and multiple readers can wait until the two-cell test reveals a question worth pursuing.
