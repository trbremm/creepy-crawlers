## 2026-12-13 11:44 — What does a short handoff actually save?

Lab #32. Maximise useful decisions per token. Keep hive research separate. Manager coordinates. Treasurer advised half on paired replay, quarter on checking, balance for repairs, reject lost follow-ups. Blind adviser predicted initial savings could vanish on reread. Project adviser predicted that losing the seed index would hurt follow-ups. Objections exchanged about unseen questions and keyed evidence. Manager selected two known records. Exploratory, no blind scoring.

A first answers already both correct (short overdue, 09:43). Before follow-up predict the opening paragraph cannot supply the number of late recoveries and whether a record remains. B (09:19) reverse readers, ask whether all seeds reverse, then ask for the three equal-gap scores at 100 ms. Expect four correct final answers per method after allowing one targeted source lookup per missing answer. Compare cumulative counters, including lookups. If uncached input plus output fails to fall, do not recommend that method based on shorter text. Compare raw input separately. Swap seed positions as a check on attribution.

Audit today's exact-worktree session files started before this chat (11:24 local cutoff). Predict repeated input dominates raw volume. Check uncached counters before choosing a target. Stop after the audit, paired pilot and reusable local implementation. No pricing assumptions.

A and B were bundled across methods. Both reviewers and Treasurer recommended one separately metered pair. C uses the 09:08 simulation, new to both readers in this trial. Random draw assigned project reader to targeted retrieval. Give both the question of fixed early wins, regret and eligible starts. Hold back which seed was absent and why. Predict a table and exam lookup saves uncached plus output through the follow-up with 39/46, 0.034 mm, 23 starts and seed 2 missing the motion gate. Any error or extra cost reverses that preference. Reader histories and caching may differ.

### Results and decision

Two advisers each read one full record and one excerpt. Both answered all four questions after repair. [A](0943-silence-needs-a-covered-window.md) had 36 late recoveries with the miss retained. [B](0919-two-gaps-answer-the-next-flash.md) reversed on all seeds. Both recovered .849/.032/.190 and selected seed 3 after the swap. Each excerpt needed a lookup. One reader batched the repair with the next full read. Two hindsight queries per source retained 1,536 of 6,212 characters. That cannot establish token savings.

[C](0908-bolt-brake-timing-forecast-versus-fixed-early.md) matched the prediction on every field for both readers without repair. Each had three counter updates including the tool call and follow-up. Session deltas from 11:46:30 to 11:47 local, excluding the manager.

| Reader | Cached input | Uncached input | Output | Total |
|---|---:|---:|---:|---:|
| Full | 51,712 | 1,914 | 121 | 53,747 |
| Targeted | 55,296 | 837 | 134 | 56,267 |

Targeted used 1,064 fewer uncached plus output tokens and 2,520 more total. Neither measure is a bill. The manager knew the record when picking terms. Context lengths, cache state, reader and tool differed. One pair supports trying a lookup when the fields are known. It cannot establish a cheaper general workflow. A and B argue for keeping an accessible source. No hive model was run.

### Where to look first

Session starts in this exact worktree from midnight to 11:24 on Dec 13, latest available cumulative counts at audit time. Active sessions can grow on rerun. These are session files, not independent tasks. No message bodies exported.

| Source | Sessions | Cached input | Uncached input | Output | First update uncached |
|---|---:|---:|---:|---:|---:|
| User threads | 11 | 170,805,248 | 1,555,480 | 443,196 | 42,203 |
| Agent-created threads | 2 | 22,754,304 | 341,468 | 90,291 | 12,404 |
| Subagents | 25 | 10,216,192 | 385,452 | 36,932 | 156,020 |
| Automatic review, separate | 3 | 3,003,392 | 377,045 | 6,188 | 77,034 |

First updates comprise 40.5% of subagent uncached input versus 2.7% in user threads. They include task content and can include inherited context. Most uncached user input arrives later. Counters do not identify waste, tool text versus instructions, owner time saved or monetary cost. Output includes reasoning where reported. Use cumulative differences because some usage events repeat.

Through 11:47:40, about five minutes in, manager plus three advisers used 2,236,672 cached, 35,004 uncached and 8,300 output tokens. This includes development and excludes subsequent reporting. The study has not paid for itself on demonstrated savings.

### Optional workflow for the next real task

1. Use the existing log as memory and the lab key as the shared reference. Carry the question, stop, reserved owner actions, unresolved choice and source path. Include column headings, units, denominators and case identities. Fetch several terms in one call. A missing term or an ambiguous match means reopen the relevant source before deciding.
2. For ordinary work start with a script or one reader. Add a specialist when a specific rival prediction could change the decision. For RESEARCH follow the existing roles. Let the manager coordinate directly where appropriate. Keep the independent review for consequential claims.
3. Record the decision, correction count, new reusable finding and effort in the same log. Count the sender, recipient and repairs together. Record owner interventions or reported time saved when available. Skip speculative estimates. Next compare batched versus serial reads on matched fresh tasks with equal starting context and swapped readers. Reject any loss of scope or accuracy. Leave local model routing experimental.

### Replay from repository root

~~~powershell
python agent_shelf/workflow.py read log/2026-12-13/0908-bolt-brake-timing-forecast-versus-fixed-early.md 'Exam.' '| Fixed early' '| Rule'
python agent_shelf/workflow.py audit 2026-12-13T00:00+01:00 2026-12-13T11:24+01:00
python agent_shelf/workflow.py audit --during 2026-12-13T11:46:30+01:00 2026-12-13T11:47+01:00
python -m unittest agent_shelf.test_workflow agent_shelf.test_compose
~~~

The local audit requires the original Codex session files. Default selects starts. With --during it counts only updates inside the interval from the same local day folder, including concurrent work. The subagent group in the last query pools both C readers. Five tests passed. No project-wide rules changed.
