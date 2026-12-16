## 2026-12-14 12:21 — Pandora maps the whole catalog including itself

Local implementation at 518229e2 with concurrent work. The previous nine
text operations became a catalog-wide lookup. [Registry](../../pandora/registry.py)
binds requests for six levels. [English routing](../../pandora/language.py)
serves both chats and the CLI. The [Pandora board](../../pandora/route.board)
can carry Pandora's own record through aim, route and report. Every registered
CLI command gets a record. A self-reference returns its name and stops.

Windows, Python 3.13.5, no training. Run `python -B -S -m unittest discover
-s pandora -t .` (21 passed), then `python -B -S -m unittest mirror.test_review
agent_shelf.test_compose` (3 passed). The inventory test binds the same request
at every port and checks every alias. The following `python -m pandora coverage`
snapshot counted 3,468 entries, 3,477 operations including planned work,
28 aliases. The neural column had 333 shelf pairs, one replay and 3,143
placeholders. No training or verification of every tool is implied.

Try `python -m pandora "How does Pandora work?"` and
`python -m pandora levels check 010`. The [scalar circuit](../../pandora/difference.json)
agreed on all 24 supplied read pairs across eight fixed scenes and three
readers. The first fixture used a one-tick claim pulse and reset it too
early. Holding it for the final 11 pair gave false, true, true, false.
The comparator does not choose relevant facts or supply the two reads.
Gestalt still consumed the eight replay cases.

Chrome at 1280 and 390 pixels passed six interactions each, including a
bound organizational request and a NEWS draft. A temporary partial source
tree without Mirror, Git, the text shelf or workflow guides passed 12 tests
and skipped three. Missing suppliers remained visible. A live log entry
arrived between parity reads and another local change altered Mirror's
summary mid-test. Switched the log fixture to a fixed day and reran with
consistent code. Kept Mirror's original five evidence categories alongside
the six port reviews and normalized aliases after the first drift.

Limits and reopening. The two wholly planned operations are pandora.neural
and pandora.learn. A learned route would need to distinguish ambiguous
requests and abstain. A generated handoff cannot prove behavioral parity.
Recheck the release inventory once the local tools enter Git.

