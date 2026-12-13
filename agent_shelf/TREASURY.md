# Read evidence once

From the repository root, put independent log lookups in one tool call. Use the lab key as JOB, with a suffix for a separate review. For a single record use the existing `read` command. If one answer determines which source to open next, wait for that answer.

~~~powershell
python agent_shelf/workflow.py batch JOB --get log/2026-12-13/0835-two-full-bits-through-the-hive-can-lose-the.md 'Exact XOR' '| Qwen A, Smol B' --get log/2026-12-13/0943-silence-needs-a-covered-window.md 'False alarms across' '| Fixed 84'
~~~

Each group returns the union of matching lines, with source, line numbers and missing terms. Include headings and units. Narrow broad matches. Inspect the source for missing terms, displaced rows or ambiguous context. Never infer absence from a literal miss.

For an overlapping follow-up add `--reuse RECEIPT` to the new batch with the same JOB and thread. The receipt comes from the previous response. Only matching lines at the same path and number with the same content can become `unchanged` references. The reader rechecks each file. Omit the flag for a full resend after truncation, compaction, context loss or a change of reader. Send the next worker the question, limits, source references and outstanding decision. Keep private session data out of briefs.

## Treasurer

Run `python agent_shelf/treasury.py status` alongside existing checks. The local database in the common Git directory at `lab/workflow.sqlite3` holds receipt hashes, source coordinates, local identifiers and counters. Each batch automatically records sources, repeated lines, missing terms, elapsed retrieval time and character counts against one old-style read per distinct file. These are diagnostics. They earn zero token credit.

For implementation or maintenance of this mechanism, run `python agent_shelf/treasury.py charge JOB` once during that dedicated turn. It registers the whole current Codex turn. Status refreshes the debit from local session counters until the turn completes and caches the result. It includes same-worktree descendants launched within the window. Already active advisers, other worktrees and work continuing after the turn need separate accounting. Missing counters keep a charge pending. Development trials cannot earn credit.

At review use one of the following with a unique evidence log per job.

~~~text
python agent_shelf/treasury.py unmatched JOB log/DAY/RESULT.md
python agent_shelf/treasury.py settle JOB pass log/DAY/RESULT.md --serial C U O --batch C U O
python agent_shelf/treasury.py settle JOB fail log/DAY/RESULT.md --serial C U O --batch C U O
~~~

Use unmatched when there is no credible comparison. Avoid running extra agents to manufacture a baseline. To settle, the Treasurer supplies measured cached input, uncached input and output in that order. Use comparable work with the same required decisions and evidence. Record the windows, independent check, follow-up, repairs and review overhead. Use `python agent_shelf/workflow.py audit --during START END` with local ISO timestamps including offsets. It groups updates in the same day folder by role. If concurrent work overlaps, isolate the reader with `usage(path, root, start, end, True)` or leave the job unmatched. Never count the same window twice.

Pass credits serial minus batch. Fail charges the batch in full. Unmatched jobs contribute zero. A pause calls for review before expanding use. Token payback requires completed costs, reviewed jobs, a passing pair, no pause and nonnegative balances in all three categories on measured work. This does not estimate subscription spend. [First trial](../log/2026-12-13/1202-workflow-batch.md)
