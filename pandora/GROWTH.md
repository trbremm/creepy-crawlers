# What Pandora can learn locally

Start a task with `python -m pandora growth brief "sparse checkout"`. Replace
the example with the goal. The brief matches words in public improvement
cases and reports recurring failures and open need IDs. It works before the
full parser imports the experiment modules. Inspect a need with
`python -m pandora needs show ID`. A match is a place to investigate.

## Hive learning during ordinary work

Every enabled growth brief counts a hit or miss under a hash of the
normalized task. A second miss flags a recurring gap. A later candidate
retains that history and calls for replay. Counts measure lookups only.

The research section of a brief reads public Argiope receipts even before
indexing. A successful `python -m pandora ship build` shares them through
the local practice database. For an existing public build run
`python -m pandora growth index` once. It scans only this checkout's
public catalog. Worktrees sharing the same database can find old versions
and new ones side by side. A key covers the entire genome and its dependency
hashes. The first log hash is checked locally. Check every relevant source
and rerun the control before relying on an old result. A matching log alone
says nothing about current code. Cached public summaries remain after a
branch disappears. Use an isolated database for work that must stay separate.

After actually testing another use, enter
`python -m pandora growth review KEY assisted "sparse inventory repair"`
with the key from the brief and your own sanitized words. The four reports
are local, assisted, failed and inconclusive. Record the evidence and actual
assistance in the work log. Reports are claims. The tool cannot verify them.
Identical reports collapse, and disagreements remain visible. Review words
are hashed individually and vulnerable to guessing. Never supply secrets.
Two matching terms from one review let a later brief recover the same
method despite new language. A single term can still search the public
title, question, ID and mechanism. At most four results are shown.
A transfer_only flag means the review qualified a result that the public
words would have missed. Check what the task asks to measure. A request
can name a method to exclude it. Never choose by rank alone.

The common hive consultation records only answered, timeout or error.
Those counts describe availability. Practice does not change model prompts
or answers. No background monitor reads chats or commands outside Pandora.
Use `PANDORA_GROWTH=0` for blind work and keep existing Needs rules in mind.

## Try a round

1. Ask `python -m pandora ask "teach yourself a question"`. On an untouched
   installation the catalog misses. Existing Needs records the question.
2. Run `python -m pandora growth teach "teach yourself a question" pandora.learn`.
   This deliberately stores a local correction. Use only a reviewed supplier.
3. Restart and ask again. Try a nearby phrase. The correction uses the exact
   normalized phrase, including case folding and trimming trailing question
   marks. The live catalog answers first. A missing supplier cannot be recalled.
4. Use `python -m pandora growth forget "teach yourself a question"` to remove
   the correction. It leaves past counts and Needs history intact.

Terminal `/teach` keeps its session scope. Explicit route files keep priority.
Web chat can use a correction but cannot write one. In either chat, try
`tools`, select a listed item, then repeat `tools`. A unique most-selected
entry gets a hint. Ties abstain. A permutation keeps the hint attached to the
same item. Changing the set starts a separate comparison. A selection does
not certify a supplier or automatically launch anything.

## Improve a local tool

Record an unresolved obstacle with a sanitized description, for example

```
python -m pandora growth obstacle "Inspect failures in a sparse tree" "Full parser needs volumes" "Expand the checkout by hand" "Run a brief with no volumes package"
```

This adds an attempt to a private development need. Repeated attempts for the
same goal stay together. Do not copy private messages into published evidence.
Reproduce the gap, find a local supplier, try the smallest change and rerun
the original task. Keep the scaffold as a comparison until the local path
passes the same check. If it fails, keep the failure and the deciding test.

For an improvement to this loop, add a public case to [growth_cases.json](growth_cases.json)
and separate intervention and control tests to [test_growth.py](test_growth.py).
Run `python -B -S -m pandora growth check`. The same check is in repo-checks.
It rejects missing or duplicate goals, missing attempts, identical or missing
tests, failures and skips. The suite is fixed in code. The ledger cannot
supply executable commands. CI can enforce submitted cases. It cannot see
unreported obstacles or prove someone tried a local tool first.

## Boundaries

`python -m pandora growth` shows totals. An exit code only describes command
completion. The CLI counts commands and startup errors. Web and terminal
questions and one-shot asks track answered, missed, suggested, recalled,
stale and failed requests. Active web Needs actions and local build requests
also contribute. Passive page reads, telemetry, hardware endpoints and pure
catalog replay stay outside this loop. This is a workbench memory. It does
not train GPT, modify creature genomes or feed the live motor loop.

Practice uses the existing private Needs SQLite database under Git's common
directory, shared by local worktrees. It stores counts, hashes of normalized
questions and choices, and reviewed supplier names. Hashes can be guessed.
Existing Needs still records unresolved text, including explicit obstacles.
Set `PANDORA_NEEDS_DB` to an isolated disposable path for experiments.
`PANDORA_GROWTH=0` disables the new memory. It does not disable pre-existing
Needs writes. For strictly read-only work use pure lookup and skip recording.
Storage faults warn without masking a normal workbench answer.
