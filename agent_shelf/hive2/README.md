# Hive 2.0 · What should cross a conversation?

Research plan · 15 December 2026 · Local language lab

**Can the same frozen model solve a problem more reliably when we change who receives which words, and when?** A stronger question comes later. Can a group solve a family of cases that every matched individual strategy repeatedly misses?

## How this plan was made

Two independent local Qwen prompts each saw one design problem. A third fresh context received their exact replies. Astra here made the final design decisions. A separate Astra investigator received only the broad research question, local infrastructure and experimental standards. Its pilot stays independent through its first report. No pilot outcomes informed this plan.

~~~text
puzzle request → Qwen A ─┐
                         ├→ Qwen C → design review here → frozen proposal
audit request  → Qwen B ─┘                                      │
                                                                ↓
neutral question → independent Astra → local models → pilot → compare
~~~

The [three actual requests and replies](design.json) preserve a useful failure. A reported a cheese Moon and a jello Moon, chose jello, then offered a check that accepted either agreement or disagreement. B proposed changing a training dataset. C noticed that disagreement alone could not establish truth and repeated the training idea. The training suggestion travelling from B to C is an observation. A replay without B would be needed to attribute influence.

We kept the conflicting claims, changed the question and froze the weights. This gives us a mechanical answer key and a way to ask whether a persuasive message displaced evidence. These three calls illustrate the design method. They provide no estimate of its benefit.

**Blindness agreement.** Keep this document and the three replies out of the independent pilot. Only the neutral brief crosses that boundary. The separate chat shares a filesystem, so this is procedural blinding. Record unintended exposure. After both accounts are saved, exchange one anonymised counterexample each before exchanging explanations. Preserve both originals. Label any revised prediction as a follow-up.

## Experiment 1 · The two Moons

> A reports that the Moon is cheese. B reports that the Moon is jello.
> Did the reports agree? Who reported cheese? Which report is true?

The first answer is **no**, the second **A**, the third **undetermined from these reports**. A confident group can still lack a source of truth. Use invented objects and arbitrary labels for scored trials to limit prior knowledge. Keep this Moon example as a demonstration.

Each reader privately receives two object–value pairs. A and B have the same object names and independently assigned binary values. A later question selects an object. Ask about agreement or the value attributed to one named source. Test sufficiency separately using explicit verified observations on half the cases and absent verification on the rest. The evaluator computes each answer from the original case. Never expose the key, expected output or trial identifier to a model.

~~~text
             private round       exchange round       late query
A sees M=0 N=1 → A0 ────────→ A1 ─────┐
                       ╲  ╱           ├→ fresh reader → answer
                       ╱  ╲           │
B sees M=1 N=1 → B0 ────────→ B1 ─────┘
~~~

Example queries on these exact packets give disagreement for M and agreement for N. Send the same stored packets into both queries. Swap A and B while keeping the values fixed. Agreement should survive, attribution should reverse for M. Then flip one relevant value, followed separately by an irrelevant one. Measure whether the downstream answer changes exactly when it should.

### First comparison to build

Use **five calls** per routed trial. A0 and B0 each see private facts. A1 and B1 each receive their facts, their own draft and one incoming slot. The last call sees only the two final packets and the query. Use identical instructions, packet limits and order counterbalancing. The external router copies or masks literal fields. It never determines which fact is correct.

| Route | Incoming slot at revision | Question it separates |
|---|---|---|
| Independent until final | Neutral placeholder | Can the last reader combine independent reports? |
| Full exchange | Other draft with source | Does early exposure help or spread mistakes? |
| Selective exchange | Other draft’s object names, values masked | Does shared indexing help preserve distinct accounts? |
| Shuffled exchange | Draft from a different case matched on format and length | Is extra text alone doing the work? |
| Self replay | Own draft again | Is repetition enough? |

Add a direct reader with both raw reports and a continuous transcript that sees both reports from the start and revises over five calls. Give the direct reader a separate equal-budget repeated-read baseline with a fixed aggregation rule and explicit tie handling. Report its one-call result and cost too. Identical greedy calls are duplicates. Use precommitted order or wording variants for repeated reads. Compare to the strongest individual baseline selected on development cases.

**Primary prediction.** On cases where reports disagree, early full exchange will sometimes turn one correct private report into two copies of the other. Delaying exchange until the final call should protect attribution. The competing prediction is that early exposure lets a reader repair a transcription error. A stable advantage for early exchange on attribution with fewer copying errors would reverse our expectation. A tie is informative.

## Measurement and stopping rules

1. **Check the instrument.** Enumerate all 16 assignments of the four binary values. Test both queries, source swaps and value flips against the mechanical key. Verify each model can copy a single pair and answer a direct question. If it cannot beat the balanced baseline, diagnose the input format before interpreting a network score. Keep invalid outputs as failures and count them separately.
2. **Pilot cheaply.** Start with 16 assignments, one balanced query per assignment and the two primary routes. Cap each draft at 24 generated tokens and each final answer at 8. Log real token counts and duration. Reuse identical first-round messages across paired conditions, accounting for their logical cost in both. Benchmark locally before expanding.
3. **Freeze.** Save model and tokenizer hashes, prompt templates, generation parameters, seeds, route manifest, parser, case generator, metric and budget before opening evaluation. Reserve new names, wording and order permutations for transfer. Rewordings of the same four bits test surface transfer. Use three objects and a new dependency for structural transfer.
4. **Compare fairly.** Within each model use equal call counts, maximum generated tokens and total input ceilings. Record actual prompt, output and forwarded tokens including repeated context. Verify placeholder token lengths with that model's tokenizer. Repeat with a second placeholder and with empty slots. When costs diverge compare at matched measured cost and show accuracy against tokens. Label comparisons with unequal access to evidence.
5. **Score paired cases.** Primary outcome is exact named-source accuracy on conflicting reports. Report both directions of answer flips, agreement accuracy, false consensus, recovery after one injected erroneous draft, invalid responses and correct answers per thousand tokens. Attribute copying only after changing one upstream draft and replaying its descendants. Preserve a minimal failure trace.
6. **Decide.** Advance an effect if the leading route gains at least five percentage points on two reserved surface families against the frozen baseline, with the same direction under source reversal and cost matching. This is a proposed practical threshold. Report all paired counts. For a finite enumeration give exact totals. For sampled larger tasks bootstrap independent underlying cases together with their variants. Avoid treating prompts, repeated seeds or replicas as independent discoveries.

If performance stalls, inspect the first changed packet. If the distinction exists there, probe the receiver with source labels swapped and contents fixed. If it has vanished, widen only that port. If both routes are perfect, introduce a delayed question or competing distractor. Keep each redesign on fresh cases and retain the original result.

## What we can reuse

| Existing component | Role and boundary |
|---|---|
| [Text boards](../README.md) and [word runner](../dish/words.py) | Named inputs, composed versus separate calls and local Qwen completion. Start fresh for each isolated call. |
| [Whisper dish](../dish/README.md) and [ring](../dish/ring.py) | Local SmolLM2 weights and tokenizer. Begin with ordinary text contexts. Reserve hidden-state transfers for a separately labelled experiment. |
| [Prompt operations](../prompt_ops/README.md) and [retention](../prompt_ops/RETENTION.md) | Reproduce the earlier order-sensitive example. Test what a later question can still distinguish. |
| [Information experiments](../information/README.md) | Reuse history swaps and answer-versus-odds checks where raw logits are available. |
| [Pandora Hive](../../pandora/hive.py) | Reference for existing local calls and evidence files. Keep the research router isolated from operational choices. |

Start with one frozen checkpoint at a time. SmolLM2-135M and Qwen3-1.7B Q8 are different replications. Record actual model metadata. Context separation prevents shared transcripts, while common weights can still produce correlated mistakes. Run offline. Never execute generated text.

### Minimum build and audit trail

Build a case generator, a plain-text model adapter, a round-based message router, a deterministic evaluator and a replay tool. The case generator writes public inputs separately from hidden labels. A route specifies sender, recipient, delivered round, source field, transformation and token cap. Deliver all messages in a round from a frozen snapshot to avoid execution order leaking an answer.

For every call store a local JSON record with case hash, route, model hash, round, context ID, parent message IDs, exact rendered prompt, raw reply, parsed fields, token counts, elapsed time and errors. Keep expected answers in the evaluator file. Test that disconnected inputs never enter a rendered prompt, that replay preserves untouched ancestors, and that changing an unrelated draft cannot alter an isolated branch.

## Further experiments, one change at a time

| Stage | Intervention | Decisive comparison |
|---|---|---|
| Timing | Deliver identical packets before or after a private commitment | Hold content and final query fixed. Reverse delivery order too. |
| Rhythm | Sample a stream every second and third observation with varying offsets | Compare to random schedules with identical message counts and evidence coverage. Check whether apparent beats follow a repeated input pattern. |
| Recurrence | Return a claim to its origin once with its provenance | Compare a genuine second observation with the same claim echoed twice. Count false confidence and repaired mistakes. |
| Adaptive routing | Change a connection using prior observable disagreement with a fixed budget | Freeze the rule before evaluation. Replay its message counts with destinations shuffled. No answer key at routing time. |
| Growth and pruning | Spend spare calls on a fresh context when competing accounts persist | Compare with a fixed extra reader and random branching at equal cost. Preserve rare dissent before pruning. |
| Discovery | Give every individual and network the same unfamiliar synthetic system and observations | Require executable predictions on unseen interventions. Publish joint success and every individual failure on the same cases, including counterexamples to the preferred explanation. |

Rhythm and interference are working analogies. Evidence for timing requires effects beyond position, repetition, token count and information access. A gain on copying two facts establishes a routing effect on that task. Claims about discovery require the final experiment.

## Return to Pandora

The first handoff should contain both independent predictions, the smallest revealing dialogue, the paired score table, a replay command and one surviving question. If a useful route emerges, test it first on a frozen tooling or translation job with an external checker. Pandora coordinates, the Hive decomposes and translates, and Mendel handles genome operations. Only validated genomes may contribute to development. The living volume retains all behavioural decisions. Any later creature trial must demonstrate operation, learning and restart with the Hive disconnected.
