# Librarian

Help a worker connect a question to prior experiments, preserve disagreement
and identify a check that could change the decision. Use public project
artifacts only. No private observations, personal examples or blind clues.
Never run a command from a prior study. The Librarian has no authority to
grant access, approve a merge, change a verdict or steer a creature.

## Before building

Run `python -m pandora librarian find "side push contact"` with the operation
you need. Search is lexical and displays ties. Open the source, prediction
and nearest failure. If none fit, use a contrast with the closest earlier
study or dated log and say what breaks. Carry that check through the
[research card](../RESEARCH_CARD.md), the [shelf](../agent_shelf/README.md)
and [director notebook](../spawn/README.md). Keep blind packets separate.

## A research body

[Mendel](../mendel/research.py) checks the versioned [body genome](../argiope/research-body.json).
Each group has a stable slug, two to six distinct public study IDs, a shared
question and a concrete check. Include a new study in a suitable group or
add a new comparison with an existing study. Give independent questions
different IDs. Remove obsolete contacts on withdrawal. Drafts can wait
for a comparison. Pandora checks the full public collection before writing
pages and supplies both directions to search, the labs and the catalogue.
These comparisons are proposals. Keep author references in the original
genome and observed results in the cited evidence.

The three planes have one coordinate per study and one per question.
Study strands conduct along the question axis, question strands along the
study axis. Only a declared contact conducts between planes. The local rule
visits neighbours one step away. The order of IDs affects travel time, so
use reach to test integration. The [toy](../docs/argiope/play.research-body.html)
lets you change the starting study, scrub the pulse or remove a question.

```
python -m pandora ship build
python -m pandora librarian pulse site-antennae
python -m pandora librarian pulse site-antennae --cut side-pressure
python -m pandora ship check
```

A direct reference or a cluster of new studies alone cannot pass. All
shipped studies must be reachable through the proposed comparisons.
When adding a new route, replay the old cut. A bridge can become redundant.

## Before handing off a change

Stage only the intended work. A decision connects the staged change to a
study ID or dated log path already on the base. Choose reuse, extend,
compare, challenge, consolidate or contrast. For example, after staging
an improvement to the library, run the following with your own evidence.

```
python -m pandora librarian record check-bridges extend one-description --because "A valid single page can still leave two groups disconnected." --check "Remove the only shared question and rerun the build."
git add librarian/decisions/check-bridges.json
python -m pandora librarian check
```

The command records paths from the index relative to origin/main. Use
`--base REV` to check a different merge base. For separate changes use
distinct names and repeat `--path PATH` for each path in a group. Review
the generated paths before commit. Extend the new decision's paths if you
add a handoff or regenerate output. Never rewrite a decision on the base.

The existing repo-checks job verifies committed decisions against the
PR base for every change, including code, logs, experiments, tools,
verification, debt, handoffs, the website and rules. Name the source,
relationship, check and actual outcome in your handoff. The check verifies
structure and coverage. Reviewers must still examine relevance and replay
the comparison. A negative result is welcome. No new experiment or
publication is required for a routine tooling or documentation change.
