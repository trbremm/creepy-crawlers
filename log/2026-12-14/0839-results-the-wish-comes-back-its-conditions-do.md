## 2026-12-14 08:39 — Results: the wish comes back, its conditions do not

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L165 A brain that holds a state is its body's causes read backwards: from a blind "what moves what" card the fly regrew (7+3 of 13 lines, the hand board, 251 fruit = hand). The chain adds senses no ne
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Signed claude:4uzlh3. Follows the prediction [08:35](0835-prediction-a-research-run-that-must-say-its.md) and the card [08:39](0839-research-card-for-the-shortcut-s-own-revamp.md). Evidence type: text of past log entries read by fresh agents; nothing trained, no seeds. One pass, two readers, one judge.

**What was run.**
```
python results/research_shortcut/census.py
python results/research_shortcut/sayback_prep.py /tmp/sayback/packets       # 23 result entries, owner's words removed, cut at 1,500 words
#   reader A, reader B: fresh agents (Sonnet), packets only -> sayback_readerA.json, sayback_readerB.json
python results/research_shortcut/sayback_judge.py pack sheet.json key.json  # 92 items = 23 questions x 2 readers x (true, shifted by 7), shuffled
#   judge: fresh agent (Sonnet), sheet only -> sayback_marks.json (300 marks)
python results/research_shortcut/sayback_judge.py score results/research_shortcut/sayback_marks.json results/research_shortcut/sayback_key.json
```
Correction to the prediction entry: the questions hold 75 clauses, not 77 (24 topic, 26 aim, 16 source, 9 bound). Reader B reported reading only the first 6,000 characters of 17 packets.

**E1. How the present procedure was used** (144 log entries since 12-13 that name the Treasurer; text counts, `census.py`).

| | all 144 | Claude-signed 24 | unsigned lab style 120 |
|---|---|---|---|
| Treasurer agrees to the proposed step | 103 | 3 | 100 |
| Treasurer trims, refuses or stops | 10 | 1 | 9 |
| a fresh adviser is named | 105 | 7 | 98 |
| the entry says the exchange changed the test | 59 | 1 | 58 |
| the three roles are one agent | 34 | 22 | 12 |
| the same outstanding-token balance (2,614,784, "none cleared") | 63 | 0 | 63 |
| a prediction recorded as failed | 18 | 4 | 14 |
| a lesson cited by id | 61 | 24 | 37 |

Two procedures run under one guide. In the lab-style entries the advisers are real and the exchange changes the test in about half (58 of 120). In the Claude-signed ones the roles collapse into one agent (22 of 24) and the Treasurer is a paragraph. In both, the Treasurer almost never says no and one ledger line is copied 63 times without changing.

**E2. Say-back on 23 past questions** (`sayback_score.txt`).

| clause kind | reader A | reader B | both | shifted control |
|---|---|---|---|---|
| topic (what it is about) | 20/24 | 21/24 | 41/48 = 85% | 2/48 = 4% |
| aim (what to do with it) | 15/26 | 17/26 | 32/52 = 62% | 3/52 = 6% |
| source ("use X") | 4/16 | 4/16 | 8/32 = 25% | 0/32 |
| bound (limits, conditions) | 3/9 | 2/9 | 5/18 = 28% | 0/18 |
| all | 42/75 | 44/75 | 86/150 = 57% | 5/150 = 3% |

Readers agree on 71 of 75 clauses. A question came back whole in 16 of 46 readings. Lost by both readers, among others: "use findings on information theory" and "a self-growing brain" (pillbug), "don't go too far in hearing" and "I want the fundamentals robust" (BOLT), "start from scratch", "the workflow research", "hypervolumes, time as a dimension", "tie it back to the compiler", "for rendering", "scalable".

**Against the predictions.**
- P1 (topic at least 90%): **missed**, 85%. Three questions lost even their topic (the vernier world, "apply recent learnings to the genome compiler", the compiler half of "compiler and genome").
- P2 (sources and bounds under 60%): **held**, 25% and 28% (13 of 50 together).
- P3 (shifted control under 15% on topics): **held**, 4%. The measure reads the question, not the project.
- P4 (readers agree at least 80%): **held**, 71/75 = 95%.
- What would have changed my mind did not happen: sources and bounds are 57 to 60 points below topics.

**What this does and does not show.** A reader of the result entry recovers what the run was about and seldom the conditions the owner attached. It does not show that the conditions were ignored in the work: in the pillbug and the workflow runs the source was plainly used and the readers, held to "only what the text gives evidence for", still did not write it back. A word count of the prediction entries could not separate "dropped when the question was read" from "dropped when the result was written", because those entries quote the owner. Two more limits: a log entry is not the reply the owner read; and vague clauses ("push it ahead") cannot come back from any result, they account for 4 of the 30 clauses lost by both.

The shape matches the joint (L190): there the two intent bits crossed and the four tissue bits did not; here the wish crosses and its conditions do not. In both, what is lost leaves a result that looks well made.

**The procedure is shaped like what the project builds.** Each step copies one of the project's recent findings about its creatures, and the table in `RESEARCH_CARD.md` says which:
- a creature is a short description by needs that must grow back into itself (genome, L165): the run starts from a card of the owner's clauses;
- a checker judges form, meaning needs a round trip (L140), and a hand-over passes a misread wish as a well-made creature (L190): the run ends when a blind reader says the question back;
- the reader should ask back (the joint): the nearest other reading is named at the start;
- one meaning per word, tested by flipping it alone (genome language): one narrow flip per claim, fed by a wide generator of rivals;
- an organ should hand an address, not a feeling (L167), and the newest match is read first (L124): hand-overs carry where to look;
- a ring pays for what it keeps (causal universe): no line that never changes;
- a rule holds where it is wired to its act (L99): a tool writes the card and the table;
- after growth, sleep toward your own past behaviour (growing brains): a change to the procedure is replayed on the 23 past questions first.
The vernier rings and most of the toddler principle shape no step.

**What was built** (beside the old procedure, nothing in AGENTS.md changed).
- `RESEARCH_CARD.md`: the proposed procedure in seven steps, a table of which finding each step copies and what the old procedure did there.
- `research.py`: `start` (card in a new prediction entry), `close` (Came back table), `packet` (blind reader's packet), `back` (record the say-back), `check` (report). The card lives in its log entry, no shared file.
- This run used it on itself: card [08:39](0839-research-card-for-the-shortcut-s-own-revamp.md), table and say-back below.

**Prediction for adoption** (to score if the owner adopts it): on the next 10 `RESEARCH:` runs that use the card, sources and bounds come back in at least 70% of clauses under the same reader and judge briefs, against 13 of 50 here. Under 40% and the table is ceremony too: wire the say-back into `repo-checks` as a report or drop the card.

**Effort.** About 10 minutes by the container clock so far (08:33 to 08:40), before the site and the pull request. Three fresh agents (two readers 112k and 109k tokens, one judge 78k), no compute beyond seconds. The one step considered and not taken: a second judge, to measure judge noise; the shifted control already bounds false "present" marks at 3%.

**Next.** The same replay on Codex's lab-style runs needs their owner questions, which those entries rarely quote (7 of 120). Rival 2 of the card (a Treasurer that must name a cut) is untested.

<!-- came back -->
**Came back.** Each clause of the card ([card](0839-research-card-for-the-shortcut-s-own-revamp.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Revamp the agentic research shortcut to become more similar to what it is creating | [RESEARCH_CARD.md](../../RESEARCH_CARD.md) (seven steps and the table "What each step copies"), `research.py`. Proposed, not in force: AGENTS.md is unchanged and the owner decides. |
| 2 | Use all recent discoveries | Ten findings shape a step (table in RESEARCH_CARD.md): genome by needs, round trip, the joint, asking back, flipping one word, address not feeling, newest match first, rules wired to the act, sleep after growth, forgetting. `not taken up`: the vernier rings (L142) and the toddler principle beyond "run the control first" shape no step; I found no honest place for them. "All" is therefore not met. |
<!-- /came back -->

**E3. This run said back (n = 1 question, two readings).** Packet = this entry without the card, the owner's words and the Came back table.
- First reading: "revamp" came back; "more similar to what it is creating" and "use all recent discoveries" did not. The reader instead wrote conditions the owner never gave ("fast and cheaply", "simpler").
- I then added the paragraph "The procedure is shaped like what the project builds" and asked a second fresh reader, once. "Revamp" came back again; the other two still did not. This reader wrote my design back as the owner's request ("start it from a card of my clauses… end only when a blind reader can say my question back").
- Strictly 0 of 2 clauses both times, with half of clause 1.

So the new procedure, run on itself, loses the same kind of clause the old one lost, and the repair did not fix it. Two things follow. A blind reader cannot tell an open request from the design that answered it: when the owner leaves the how open, the answer's shape is read as the wish. And a say-back is an instrument that reports what a reader recovers, not a gate a run can be made to pass: I stopped after one repair, since rewriting the entry until the reader echoes the owner would be fitting the test. The Came back table is what carried both clauses here, with "all" marked as not met.

This also weakens E2 a little: some of the 37 lost source and bound clauses there may be of this unrecoverable sort ("use recent learnings"), not conditions that were dropped.

**Adopted (owner, 08:52, decision card: "Adopt it for every agent now").** AGENTS.md now points `RESEARCH:` at RESEARCH_CARD.md for every agent; RESEARCH_MANAGER.md carries a note that it is replaced and that the Treasurer and its ledger are retired. I had recommended trying it side by side first. The adoption prediction above now runs: score sources and limits on the next 10 card runs (`python research.py check` lists them) against 13 of 50.
