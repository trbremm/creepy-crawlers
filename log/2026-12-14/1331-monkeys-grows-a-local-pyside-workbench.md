## 2026-12-14 13:31 — Monkeys grows a local PySide workbench

The open question was whether a new local phrase could change a running
widget and then whether one edit could travel without copying its source app.
Predictions in the SPAWN notebook under monkeys-local-001 and monkeys-edit-001.

Installed PySide6 Essentials 6.12.1 for Python 3.13.5. Run
`python -m unittest -v monkeys.test_studio` from the root. Qt offscreen,
fixed examples, no randomized training. First 4/4 passed. One subsequent
import failed during a concurrent Pandora change while pandora/it.py was
missing. With it present all 5/5 passed in 1.836 s. Also inspected a native
Windows Qt rendering because the offscreen backend displayed boxes for fonts.

[Monkeys](../../monkeys/README.md) uses Pandora catalog and SteamPunk search
in brain.py to find examples. The editor in __main__.py can teach whole
scripts or one changed block. Five hand-written seed widgets supply behavior.
No external model. A cold moon beans query abstained, then two successive
lessons produced amber and green labels after reopening the database.
One click and two words produced 1 and 2 words in the composed preview.
The ocean edit changed just the background on notes and refused both zero
and two matching blocks. Qt controls were exercised in process, launch,
stop and output separately through QProcess.

This tests local example retrieval and exact edit reuse. Try two similar
lessons with opposite intent next to measure mistaken selection.

