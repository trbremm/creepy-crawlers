# Oppenheimer • memory between Codex threads

## Project priority · Relative timing in learned connections

Start with the [research brief for lab #362](../log/2026-12-18/2234-relative-time.md) and [original probe-timing handoff](memory/probe-timing-f8c02cd8798f-2208-einstein-probe.json). Check whether changing the delay of the body and its internal motor copy together preserves the learned timing. Keep a helpful correction and reaching the goal as separate outcomes.

## Using the memory

From the repository root, try the same evidence with a different question.

~~~powershell
python -m oppenheimer brief "Who got faster after the deadline verdict?" --compact
python -m oppenheimer brief "How can Codex summarization lose the exposure labels?" --role reviewer
python -m oppenheimer consolidate
python -m oppenheimer replay
~~~

A brief preserves the owner's words, optional `--limit` and `--stop`, and the
current commit. It searches committed dated log files at HEAD. Use `--ref origin/main` to search a fetched branch without switching worktrees. Role definitions and cards come from your checkout. Read a hit
with `git show REVISION:PATH`. Check the experimental control. A preview
is the start of the note and can contain a prediction. A match is a place
to look. It carries no authority. The full brief includes a typed
[board](../agent_shelf/README.md) for a single operator. Roles are explorer,
researcher, observer, reviewer and integrator. Changing roles changes the
questions asked of evidence. No agents, models or network calls are started.

Try the [hidden fault experiment](https://github.com/trbremm/creepy-crawlers/blob/8e4b43ed/oppenheimer/faults/README.md) to check when an earlier diagnosis fails.

## Ask Toddler

When two explanations fit the same observations, ask the Council's
[curiosity specialist](../PROJECT_SPECIALISTS.md#asking-a-useful-question)
what to try next. Run `python -m oppenheimer toddler` for the Genesis
example or pass a [local observation file](../toddler/README.md).
For a priced sequence, run `python -m oppenheimer toddler toddler/switches.json --budget 2`.
The command proposes a question. It never conducts an experiment or contacts a teacher.

## Track Council dependence

Run `python -m oppenheimer dependence` for the latest [Council GPT ledger](DEPENDENCE.md).
It reports explicit research assistance separately from runtime model use.

## Leave a finding for someone else

1. Commit the source log. Copy a [sample](memory/handoff-recovery-a822c0ab559b-1214-hive-handoff.json)
   to a scratch file outside the memory directory. Replace every field.
   Use the full commit from `git rev-parse HEAD` and a repository-relative log path.
   Keep the same lowercase topic for the same proposition. Use a new topic
   for a new proposition. Labels are author assessments, one of
   `supports`, `challenges`, `open`. Include likely consumers in audience.
2. Run `python -m oppenheimer remember PATH` once. Inspect and commit the new JSON
   alongside the evidence history. The filename prevents accidental replacement.
   Anyone with these files and the Git objects can resume the investigation.
   Pending local cards are visible immediately. Keep private data out.
3. Run `python -m oppenheimer consolidate`. It groups by explicit topic and flags
   opposing assessments, repeated Git blobs, changed sources and open questions.
   Distinct blobs may share the same underlying trial. Read both. Keep disputes
   and write the resolving test in a new log. Only the normal review process
   can change rules or qualify a part. Fetch missing history in shallow clones.

A brief adds topic, audience, intent and next test to the searchable words
of each current source. A match brings the whole topic, including challenges,
into view. Changed sources are flagged and receive no extra terms. A simple
weighted word count favours uncommon matching words and repeated terms.
There is no inference of semantic equivalence or causal independence.

## Run a controlled change

Copy [genome.json](genome.json) outside this folder. Change title_weight to
zero. Run `python -m oppenheimer compare PATH` to see paired ranks. Try
`python -m oppenheimer --genome PATH brief "your question"` to express a proposed
board. The schema accepts only version, budget, weight and shelf role bindings.
Board signatures are checked by the existing composer. Review candidate
changes as ordinary diffs. The comparison never installs a winner.

[Cases](cases.json) pair a later question with a known predecessor.
[Replay](result.json) freezes the December 13 log corpus at a822c0ab and
admits only files stamped earlier that day. Several were committed together.
Later edits inside early files may survive. Questions were written with
knowledge of the history. This is a development benchmark for retrieval,
not a reconstruction of past Codex sessions. Cards are excluded from replay.

* none supplies no records. keyword uses lookup.py's log title threshold.
* titles and body use the same lookup scorer with any positive overlap.
* associated uses weighted full text. shuffled permutes the addresses for
  those same scores with `--seed 41`. All arms have at most five slots.

For a separate decision test, use `python -m oppenheimer replay --export NEW_DIRECTORY`.
Give each independent reader only one packet, with a neutral filename and
no repository access. Ask for the source, one intervention and its failing
control. Record abstentions. Compare decisions against the original question,
including valid alternatives. Measure reading cost separately as lengths differ.
Repeat on fresh questions chosen before seeing answers. Follow delegation
permissions. The [separate decision pilot](https://github.com/trbremm/creepy-crawlers/blob/8e4b43ed/log/2026-12-17/1229-does-astra-improve-a-fresh-investigator-s-next.md)
used six new questions, two excerpts per aided case and three readers.
In the pilot checkout at 8e4b43ed run `python -m oppenheimer.score_decisions` to audit the recorded scores.

Run `python -m unittest oppenheimer.test_oppenheimer agent_shelf.test_compose`.

## Thiago intake

[Thiago](../council/thiago/README.md) joins from the 2026-12-18-0909 round.
Run `python -B -S -m oppenheimer thiago` for the synthetic baseline.
Keep private forecasts and outcomes out of retrieval and the Council ledger.
