## 2026-12-14 16:59 — Monkeys tries a fourth phrase

Owner goal “Improve Monkeys after Pandora's recent improvements”. The studio
already used SteamPunk. Director prediction `monkeys-phrases-01` tested
[Pandora's phrase rule](1654-pandora-phrase-combinations.md) at the editor.
Would ordinary matching already separate a supported change from a new word?

On a clean database ordinary Draft chose counter.py for both “track daily
score” and “track remote score”. With [three links](../../monkeys/README.md#teach-three-phrases-and-try-a-fourth)
the first suggestion produced a counter whose + changed 0 to 1. The remote
request left the editor unchanged even after a valid notes request in the same
prompt. Removing each link in turn or pointing it at notes blocked all six
attempts. A correction to notes survived reopening in a separate process.
The links select existing code. They teach no storage or networking.

An independent set of three links let “dice and make it navy” add dice
and apply a taught color edit together. Undo restored the previous editor.
The first layout grew to 1330 pixels minimum width here. Moving phrase
controls to their own row reduced that to 1204 in offscreen Qt.

Run `python -B -m unittest discover -s monkeys -t .` (13 passed) and
`python -B -m unittest pandora.test_learn pandora.test_steampunk` (9 passed).
Studio tests use temporary databases and simulate dialog choices. A separate
offscreen run used the actual Qt chooser and a fresh Python process.
Keep this optional. These hand-picked examples establish wiring only.
Revisit when two changes interact and a supported combination selects
the wrong lesson.
