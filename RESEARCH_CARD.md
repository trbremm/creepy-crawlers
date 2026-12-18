# Research card

Before starting each effort, [answer Historian](librarian/INTAKE.md) outside any blind packet. At planning and handoff, follow the [Librarian](librarian/ROLE.md). Carry the earlier comparison and its deciding control outside any blind brief.

**In force since 2026-12-14 for every agent (owner's decision): this is the procedure behind `RESEARCH:`.** It replaces [Research Manager](RESEARCH_MANAGER.md), which stays as history. Start with `RESEARCH: Can a creature keep a bearing through an occlusion?`, optionally with a limit or stopping point. The prefix authorizes scoped delegation to fresh readers and specialist advisers unless the owner limits it; it also authorizes the [results branch push](#push-the-results) and grants no other publication or merge permissions. Working alone is fine: say which judgments came from one agent. Evidence and the comparison with the old procedure: [docs/workflow/](docs/workflow/index.html#card), [results](log/2026-12-14/0835-prediction-a-research-run-that-must-say-its.md).

A research run is built like the project's creatures. It is grown from a short card written by needs. It is finished when a reader who sees only the result can say the question back. In between, a wide generator of rivals is coupled to one narrow test that can fail.

## The run

1. **Write the card.** `python research.py start "<the owner's words>" --title "Public effort title" --history FILE --by <agent>:<session>` opens the prediction entry with the owner's words split into clauses. Give each clause a kind and never reword it: **need** (what the owner wants to know or have), **use** (a source to draw on), **keep** (a limit), **stop**. A clause this run will not serve is marked `not taken up: why` at the start, not discovered missing at the end. Then say your reading back in one sentence and name the nearest other reading that would change the first experiment. Start on the likelier one without waiting; the other stays in the entry as an address.

2. **Generate wide.** Collect at least three rivals (readings, explanations, designs) from different places: `python lookup.py <words>` and the newest matching log entry, read outward from now, first match first; the shelf; a reader who has not seen the project, when delegation is allowed ([domain brief](SPECIALIST_COORDINATOR.md#briefs-to-copy)). Nothing is cut for sounding too big. Rivals you do not test stay in the entry as seeds for the next run.

3. **Test narrow.** Flip one thing alone with the rest frozen. Before running, write the prediction that can fail and a control that should fail, and run the control first. A claim that was read but not flipped is labelled `read, not tested`.

4. **Hand over addresses.** Between agents and in the result, pass where to look: a file, a command, a tick, or the pair of cases that tells two answers apart. A verdict without an address is a feeling. An adviser sends its distinguishing pair, not its conclusion.

5. **Follow the surprise.** A failed prediction reopens step 2; it is not a reason to tune. Save the odd run first. Before a costly extension, write one line: the cheapest credible alternative and what stopping now would lose. Record effort from the clock. Leave out any line that reads the same in every entry.

6. **Grow back.** `python research.py close <card entry> [<result entry>]` adds the **Came back** table to the result: each clause of the card with the address where the result answers it, or `not taken up: why`. When a fresh reader is available, `python research.py packet <result entry>` makes its packet (the result without the card or the owner's words); the reader writes the question back and `python research.py back <card entry> --text "…" --lost 2,5` records which clauses were lost. Tell the owner the lost clauses in the reply. A say-back by the author does not count; without a fresh reader say so, and the table stands alone.

7. **Leave a part.** One of: a lesson with a cue in [LESSONS.md](LESSONS.md), a check that runs in a workflow, a pool lead, a debt item. Write the next open question as a card (the `start` command), so any agent on any model can grow it.

`python research.py check` lists cards with no table, tables with empty rows and cards never said back (report only).

## Push the results

Unless the owner directs otherwise, commit and push at the agreed stopping point, including negative or inconclusive findings. Use the assignment's dedicated branch or create `research/<short-topic>` from a clean remote base. Review the outgoing commits and include only the assignment's log, code and supporting evidence. Never force-push, push to `main` or merge under this directive.

Push to `origin` and check that the remote branch points to the result commit before reporting completion. Report the branch and commit hash. If the push or verification fails, preserve the local work and explain the blocker.

## What each step copies

| Step | The project's finding | What the old procedure did |
|---|---|---|
| Card by needs, clause by clause | A creature is a short description by needs that must grow back into itself ([L165](LESSONS.md), genome [SPEC](genome/SPEC.md)) | Kept "the owner's question" as one block |
| Said back by a blind reader | A checker judges form; meaning needs a round trip ([L140](LESSONS.md)). A hand-over filters errors by kind and a misread wish passes as a well-made creature ([L190](LESSONS.md)) | No check that the result answers the question. On 23 past runs the wish came back in 85% of clauses, its sources and limits in 26% |
| Other reading named at the start | The reader should ask back ([joint](joint/README.md)) | Asked only when the prefix was empty |
| Wide generator, one narrow flip | One meaning per word, tested by flipping it alone ([genome language](genome/SPEC.md)); mini schools that compound | Two advisers and a Treasurer on every run |
| Addresses, not verdicts | A frozen model takes an address, not a feeling ([L167](LESSONS.md)); read the newest match first ([L124](LESSONS.md)) | Advisers send conclusions; "a pair of situations" was an occasional comparison |
| No line that never changes | What a ring keeps, it pays for; a constant carries nothing ([causal universe](volumes/README.md)) | 63 of 144 entries repeat one outstanding-token balance |
| One line before a costly extension | A gate that cannot say no is not a test | Treasurer agreed in 103 entries, trimmed or stopped in 10 |
| The tool writes the skeleton | A rule holds where it is wired to its act ([L99](LESSONS.md)): 3/21 as a template, 16/20 from a tool, 44/48 with a CI report | A guide to read |
| Replay on past runs when this guide changes | After growth, sleep toward your own past behaviour keeps the skills | "Tune the workflow" with no replay |

## When this guide changes

Replay it before adopting the change: `results/research_shortcut/` holds 23 past questions with their clauses, the packet builder and the judge sheet. A change that loses clauses the current guide brings back is not kept.

## What stays from Research Manager

The prediction before the run, the saved odd run, the owner's stopping point, the disclosure of which judgments came from one agent, the [index test](SPECIALIST_COORDINATOR.md#did-we-lose-the-index-to-meaning), and the specialist briefs when an outsider's reading is wanted. The Treasurer's question survives as the one line in step 5; the separate role and its ledger do not.
